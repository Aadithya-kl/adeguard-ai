import io
import json
import logging
import os
import tempfile
from typing import Any

import pdfplumber
import spacy
from dotenv import load_dotenv
from fastapi import FastAPI, File, HTTPException, UploadFile
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse, StreamingResponse
from openai import OpenAI
from pydantic import BaseModel, Field, field_validator
from reportlab.lib.pagesizes import letter
from reportlab.pdfgen import canvas

try:
    import boto3
except Exception:  # boto3 optional
    boto3 = None

# -------------------------------
# ENV + LOGGING
# -------------------------------
load_dotenv()
OPENAI_API_KEY = os.getenv("OPENAI_API_KEY")
OPENAI_MODEL = os.getenv("OPENAI_MODEL", "gpt-4.1-mini")
AWS_S3_BUCKET = os.getenv("AWS_S3_BUCKET")
AWS_REGION = os.getenv("AWS_REGION", "us-east-1")

logging.basicConfig(
    level=os.getenv("LOG_LEVEL", "INFO"),
    format="%(asctime)s [%(levelname)s] %(name)s: %(message)s",
)
logger = logging.getLogger("adeguard")

app = FastAPI(title="ADEGuard API", version="2.0.0")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

nlp = spacy.load("en_core_sci_sm")

ADE_KEYWORDS = [
    "pain",
    "fever",
    "headache",
    "nausea",
    "vomiting",
    "dizziness",
    "fatigue",
    "rash",
]
SEVERITY_WORDS = ["mild", "moderate", "severe"]


class InputText(BaseModel):
    text: str = Field(min_length=15, max_length=12000)

    @field_validator("text")
    @classmethod
    def non_blank_text(cls, value: str) -> str:
        if not value.strip():
            raise ValueError("Input text cannot be empty")
        return value


class ReportRequest(BaseModel):
    analysis: dict[str, Any]


def is_valid_medical_text(text: str) -> bool:
    keywords = ["pain", "fever", "headache", "nausea", "drug", "vaccine"]
    lowered = text.lower()
    return any(word in lowered for word in keywords)


def normalize_symptom(name: str) -> str:
    name = name.lower()
    for word in SEVERITY_WORDS:
        name = name.replace(word, "")
    return name.strip()


def get_medical_cluster(symptom: str) -> str:
    s = symptom.lower()
    if "headache" in s or "dizziness" in s:
        return "Neurological"
    if "chest" in s or "heart" in s:
        return "Cardiovascular"
    if "fever" in s or "fatigue" in s:
        return "Systemic"
    if "nausea" in s or "vomit" in s:
        return "Gastrointestinal"
    if "rash" in s:
        return "Dermatological"
    return "General"


def calculate_risk(symptoms: list[dict[str, str]]) -> str:
    severe = sum(1 for s in symptoms if s["severity"] == "severe")
    if severe >= 2:
        return "HIGH"
    if severe == 1:
        return "MEDIUM"
    return "LOW"


def generate_alerts(symptoms: list[dict[str, str]]) -> list[str]:
    alerts: list[str] = []
    for symptom in symptoms:
        if symptom["severity"] == "severe":
            alerts.append(f"Severe {symptom['name']} detected")
    if len(symptoms) >= 3:
        alerts.append("Multiple symptoms detected")
    return alerts


def generate_ai_insight(symptoms: list[dict[str, str]], drug: str, risk: str) -> dict[str, str]:
    if not symptoms:
        return {
            "clinical_explanation": "No significant medical issues detected.",
            "risk_reasoning": "No severe symptom combinations identified.",
            "suggested_actions": "Continue standard monitoring.",
        }

    unique_symptoms = sorted({s["name"] for s in symptoms})
    symptom_text = ", ".join(unique_symptoms)

    fallback = {
        "clinical_explanation": f"Symptoms ({symptom_text}) were reported after {drug}.",
        "risk_reasoning": f"Risk is {risk} based on detected severity patterns.",
        "suggested_actions": "Monitor symptom progression and escalate if severe symptoms worsen.",
    }

    if not OPENAI_API_KEY:
        return fallback

    try:
        client = OpenAI(api_key=OPENAI_API_KEY)
        prompt = f"""
Analyze this patient report and return JSON with keys:
key_symptoms, severity_classification, risk_level, clinical_explanation, suggested_next_steps.

Symptoms: {symptom_text}
Drug: {drug}
Risk Level: {risk}
"""
        response = client.chat.completions.create(
            model=OPENAI_MODEL,
            messages=[{"role": "user", "content": prompt}],
            response_format={"type": "json_object"},
            max_tokens=400,
        )
        payload = json.loads(response.choices[0].message.content)
        return {
            "clinical_explanation": payload.get("clinical_explanation", fallback["clinical_explanation"]),
            "risk_reasoning": payload.get("severity_classification", fallback["risk_reasoning"]),
            "suggested_actions": payload.get("suggested_next_steps", fallback["suggested_actions"]),
        }
    except Exception as exc:
        logger.warning("OpenAI summary failed: %s", exc)
        return fallback


def build_pdf_bytes(analysis: dict[str, Any]) -> bytes:
    buffer = io.BytesIO()
    pdf = canvas.Canvas(buffer, pagesize=letter)
    y = 760

    pdf.setFont("Helvetica-Bold", 15)
    pdf.drawString(50, y, "ADEGuard Clinical Report")
    y -= 32

    pdf.setFont("Helvetica", 10)
    lines = [
        f"Risk Level: {analysis.get('risk_level', 'N/A')}",
        f"Drug: {analysis.get('drug', 'Not detected')}",
        f"Symptoms: {', '.join([s.get('name','') for s in analysis.get('symptoms', [])]) or 'None'}",
        f"Alerts: {', '.join(analysis.get('alerts', [])) or 'None'}",
        "",
        "Clinical Explanation:",
        analysis.get("clinical_explanation", "N/A"),
        "",
        "Suggested Actions:",
        analysis.get("suggested_actions", "N/A"),
    ]

    for line in lines:
        if y < 60:
            pdf.showPage()
            y = 760
            pdf.setFont("Helvetica", 10)
        pdf.drawString(50, y, line[:110])
        y -= 18

    pdf.save()
    buffer.seek(0)
    return buffer.getvalue()


def maybe_upload_to_s3(pdf_data: bytes, filename: str) -> str | None:
    if not AWS_S3_BUCKET or boto3 is None:
        return None

    try:
        s3 = boto3.client("s3", region_name=AWS_REGION)
        s3.put_object(
            Bucket=AWS_S3_BUCKET,
            Key=filename,
            Body=pdf_data,
            ContentType="application/pdf",
        )
        return f"https://{AWS_S3_BUCKET}.s3.{AWS_REGION}.amazonaws.com/{filename}"
    except Exception as exc:
        logger.warning("S3 upload failed: %s", exc)
        return None


@app.exception_handler(Exception)
async def global_exception_handler(_, exc: Exception):
    logger.exception("Unhandled server error: %s", exc)
    return JSONResponse(status_code=500, content={"error": "Internal server error"})


@app.post("/upload")
async def upload_pdf(file: UploadFile = File(...)):
    if file.content_type != "application/pdf":
        raise HTTPException(status_code=400, detail="Only PDF files are supported")

    temp_path = None
    try:
        with tempfile.NamedTemporaryFile(delete=False, suffix=".pdf") as tmp:
            temp_path = tmp.name
            tmp.write(await file.read())

        text_chunks = []
        with pdfplumber.open(temp_path) as pdf:
            for page in pdf.pages:
                extracted = page.extract_text() or ""
                text_chunks.append(extracted)

        combined_text = " ".join(text_chunks).strip()
        if not combined_text:
            raise HTTPException(status_code=422, detail="No extractable text found in PDF")
        return {"text": combined_text}
    finally:
        if temp_path and os.path.exists(temp_path):
            os.remove(temp_path)


@app.post("/analyze")
def analyze(data: InputText):
    text = data.text
    if not is_valid_medical_text(text):
        raise HTTPException(status_code=422, detail="Invalid or irrelevant medical input")

    doc = nlp(text)
    raw_symptoms = []

    for ent in doc.ents:
        if any(word in ent.text.lower() for word in ADE_KEYWORDS):
            severity = "unknown"
            for word in SEVERITY_WORDS:
                if word in ent.text.lower():
                    severity = word
            if severity == "unknown":
                for i in range(max(0, ent.start - 2), ent.start):
                    if doc[i].text.lower() in SEVERITY_WORDS:
                        severity = doc[i].text.lower()
            raw_symptoms.append({"name": ent.text.lower().strip(), "severity": severity})

    seen = set()
    symptoms = []
    for symptom in raw_symptoms:
        base = normalize_symptom(symptom["name"])
        if base and base not in seen:
            seen.add(base)
            symptoms.append({"name": base, "severity": symptom["severity"]})

    drug = "Not detected"
    for ent in doc.ents:
        txt = ent.text.lower()
        if "pfizer" in txt:
            drug = "Pfizer vaccine"
            break
        if "vaccine" in txt:
            drug = ent.text

    clusters: dict[str, list[str]] = {}
    for symptom in symptoms:
        cname = get_medical_cluster(symptom["name"])
        clusters.setdefault(cname, []).append(symptom["name"])

    risk = calculate_risk(symptoms)
    alerts = generate_alerts(symptoms)
    ai = generate_ai_insight(symptoms, drug, risk)

    return {
        "symptoms": symptoms,
        "drug": drug,
        "clusters": clusters,
        "risk_level": risk,
        "alerts": alerts,
        **ai,
    }


@app.post("/download-report")
def download_report(payload: ReportRequest):
    pdf_data = build_pdf_bytes(payload.analysis)
    s3_key = f"reports/adeguard_report_{os.urandom(4).hex()}.pdf"
    report_url = maybe_upload_to_s3(pdf_data, s3_key)

    if report_url:
        return {"url": report_url}

    return StreamingResponse(
        io.BytesIO(pdf_data),
        media_type="application/pdf",
        headers={"Content-Disposition": 'attachment; filename="adeguard_report.pdf"'},
    )
