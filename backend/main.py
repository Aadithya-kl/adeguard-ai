from fastapi import FastAPI, UploadFile, File
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
import spacy
from sentence_transformers import SentenceTransformer
import pdfplumber
import os
from dotenv import load_dotenv
from openai import OpenAI

# -------------------------------
# LOAD ENV
# -------------------------------
load_dotenv()
API_KEY = os.getenv("OPENAI_API_KEY")

app = FastAPI()

# -------------------------------
# CORS
# -------------------------------
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# -------------------------------
# MODELS
# -------------------------------
nlp = spacy.load("en_core_sci_sm")
model = SentenceTransformer('all-MiniLM-L6-v2')

ADE_keywords = [
    "pain", "fever", "headache", "nausea",
    "vomiting", "dizziness", "fatigue", "rash"
]

severity_words = ["mild", "moderate", "severe"]

class InputText(BaseModel):
    text: str


# -------------------------------
# PDF UPLOAD
# -------------------------------
@app.post("/upload")
async def upload_pdf(file: UploadFile = File(...)):
    text = ""

    try:
        with pdfplumber.open(file.file) as pdf:
            for page in pdf.pages:
                extracted = page.extract_text()
                if extracted:
                    text += extracted + " "
    except Exception as e:
        return {"error": f"Failed to read PDF: {str(e)}"}

    return {"text": text}


# -------------------------------
# VALIDATION
# -------------------------------
def is_valid_medical_text(text):
    keywords = ["pain", "fever", "headache", "nausea", "drug", "vaccine"]
    return any(word in text.lower() for word in keywords)


# -------------------------------
# NORMALIZE SYMPTOMS (🔥 FIX)
# -------------------------------
def normalize_symptom(name):
    name = name.lower()
    for word in severity_words:
        name = name.replace(word, "")
    return name.strip()


# -------------------------------
# CLUSTER CATEGORY
# -------------------------------
def get_medical_cluster(symptom):
    s = symptom.lower()

    if "headache" in s or "dizziness" in s:
        return "Neurological"
    elif "chest" in s or "heart" in s:
        return "Cardiovascular"
    elif "fever" in s or "fatigue" in s:
        return "Systemic"
    elif "nausea" in s or "vomit" in s:
        return "Gastrointestinal"
    elif "rash" in s:
        return "Dermatological"
    else:
        return "General"


# -------------------------------
# RISK
# -------------------------------
def calculate_risk(symptoms):
    severe = sum(1 for s in symptoms if s["severity"] == "severe")

    if severe >= 2:
        return "HIGH"
    elif severe == 1:
        return "MEDIUM"
    else:
        return "LOW"


# -------------------------------
# 🤖 GPT + FALLBACK (FIXED)
# -------------------------------
def generate_ai_summary(symptoms, drug, risk):

    if not symptoms:
        return "No significant medical issues detected."

    # 🔥 remove duplicates
    unique_names = list(set([s["name"] for s in symptoms]))
    symptom_text = ", ".join(unique_names)

    try:
        if not API_KEY:
            raise Exception("Missing API key")

        client = OpenAI(api_key=API_KEY)

        prompt = f"""
        Patient symptoms: {symptom_text}
        Drug: {drug}
        Risk Level: {risk}

        Provide a short clinical explanation.
        """

        response = client.chat.completions.create(
            model="gpt-4.1-mini",
            messages=[{"role": "user", "content": prompt}],
            max_tokens=150
        )

        return response.choices[0].message.content.strip()

    except Exception:
        return f"The patient reports {symptom_text} after receiving {drug}. Based on symptom severity and combination, the overall clinical risk is assessed as {risk}."


# -------------------------------
# ALERTS
# -------------------------------
def generate_alerts(symptoms):
    alerts = []

    for s in symptoms:
        if s["severity"] == "severe":
            alerts.append(f"Severe {s['name']} detected")

    if len(symptoms) >= 3:
        alerts.append("Multiple symptoms detected")

    return alerts


# -------------------------------
# MAIN ANALYSIS
# -------------------------------
@app.post("/analyze")
def analyze(data: InputText):

    text = data.text

    if not is_valid_medical_text(text):
        return {"error": "Invalid or irrelevant medical input."}

    doc = nlp(text)

    raw_symptoms = []

    # -------------------------------
    # EXTRACT SYMPTOMS
    # -------------------------------
    for ent in doc.ents:
        if any(word in ent.text.lower() for word in ADE_keywords):

            severity = "unknown"

            for word in severity_words:
                if word in ent.text.lower():
                    severity = word

            if severity == "unknown":
                for i in range(max(0, ent.start-2), ent.start):
                    if doc[i].text.lower() in severity_words:
                        severity = doc[i].text.lower()

            raw_symptoms.append({
                "name": ent.text.lower().strip(),
                "severity": severity
            })

    # -------------------------------
    # 🔥 CLEAN DUPLICATES (FINAL FIX)
    # -------------------------------
    seen = set()
    symptoms = []

    for s in raw_symptoms:
        base = normalize_symptom(s["name"])

        if base not in seen:
            seen.add(base)
            symptoms.append({
                "name": base,
                "severity": s["severity"]
            })

    # -------------------------------
    # DRUG DETECTION
    # -------------------------------
    drug = "Not detected"

    for ent in doc.ents:
        txt = ent.text.lower()

        if "pfizer" in txt:
            drug = "Pfizer vaccine"
            break
        elif "vaccine" in txt:
            drug = ent.text

    # -------------------------------
    # 🔥 CLEAN CLUSTERS (NO SPAM)
    # -------------------------------
    clusters = {}

    for s in symptoms:
        cluster_name = get_medical_cluster(s["name"])
        clusters.setdefault(cluster_name, set()).add(s["name"])

    clusters = {k: list(v) for k, v in clusters.items()}

    # -------------------------------
    # FINAL FEATURES
    # -------------------------------
    risk = calculate_risk(symptoms)
    alerts = generate_alerts(symptoms)
    ai_summary = generate_ai_summary(symptoms, drug, risk)

    return {
        "symptoms": symptoms,
        "drug": drug,
        "clusters": clusters,
        "risk_level": risk,
        "alerts": alerts,
        "ai_summary": ai_summary
    }