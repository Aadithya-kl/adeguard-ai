from sentence_transformers import SentenceTransformer
import hdbscan

symptoms = [
    "mild headache",
    "severe headache",
    "chronic headache",
    "head pain",
    "high fever",
    "low fever",
    "mild fever",
    "severe fever",
    "chest pain",
    "sharp chest pain",
    "mild chest pain",
    "severe chest pain"
]

model = SentenceTransformer('all-MiniLM-L6-v2')

embeddings = model.encode(symptoms)

clusterer = hdbscan.HDBSCAN(min_cluster_size=2, min_samples=1)
labels = clusterer.fit_predict(embeddings)

for symptom, label in zip(symptoms, labels):
    print(f"{symptom} → Cluster {label}")