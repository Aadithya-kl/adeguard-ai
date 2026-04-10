import spacy
from sentence_transformers import SentenceTransformer
import hdbscan

# Load models
nlp = spacy.load("en_core_sci_sm")
model = SentenceTransformer('all-MiniLM-L6-v2')

# Input text
text = "Patient experienced severe headache and mild fever after taking Pfizer vaccine with chest pain"

doc = nlp(text)

ADE_keywords = ["pain", "fever", "headache"]
severity_words = ["mild", "moderate", "severe"]

# -------------------------------
# ADE + SEVERITY EXTRACTION
# -------------------------------
symptoms = []
clean_symptoms = []

print("ADEs with Severity:")
print("-------------------")

for ent in doc.ents:
    if any(word in ent.text.lower() for word in ADE_keywords):

        severity = "unknown"

        # detect severity inside entity
        for word in severity_words:
            if word in ent.text.lower():
                severity = word

        # detect severity before entity
        if severity == "unknown":
            start = ent.start
            for i in range(max(0, start-2), start):
                if doc[i].text.lower() in severity_words:
                    severity = doc[i].text.lower()

        print(f"{ent.text} → {severity}")

        symptoms.append(ent.text)

        # 🔥 CLEAN BASE FORM
        base = ent.text.lower()
        for word in severity_words:
            base = base.replace(word, "").strip()

        clean_symptoms.append(base)

# -------------------------------
# DRUG EXTRACTION
# -------------------------------
print("\nDrugs:")
print("------")

for ent in doc.ents:
    if "vaccine" in ent.text.lower() or "pfizer" in ent.text.lower():
        print(ent.text)

# -------------------------------
# CLUSTERING (FINAL FIXED VERSION)
# -------------------------------
print("\nClusters:")
print("---------")

# 🔥 Expand data (VERY IMPORTANT for clustering)
expanded = []

for s in clean_symptoms:
    expanded.append(s)
    expanded.append("mild " + s)
    expanded.append("severe " + s)

# Remove duplicates
expanded = list(set(expanded))

# Convert to embeddings
embeddings = model.encode(expanded)

# ✅ Correct HDBSCAN config
clusterer = hdbscan.HDBSCAN(
    min_cluster_size=2,
    min_samples=1
)

labels = clusterer.fit_predict(embeddings)

# Output clusters
for symptom, label in zip(expanded, labels):
    print(f"{symptom} → Cluster {label}")