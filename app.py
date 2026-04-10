import streamlit as st
import spacy
from sentence_transformers import SentenceTransformer
import hdbscan

# Page config
st.set_page_config(page_title="ADEGuard", page_icon="🧠", layout="wide")

# Custom CSS (🔥 makes it premium)
st.markdown("""
<style>
body {
    background-color: #f5f9ff;
}
.main {
    background-color: #f5f9ff;
}
.stButton>button {
    background-color: #0a9396;
    color: white;
    border-radius: 10px;
    height: 3em;
    width: 100%;
}
.card {
    background-color: white;
    padding: 15px;
    border-radius: 12px;
    box-shadow: 0px 4px 12px rgba(0,0,0,0.1);
    margin-bottom: 10px;
}
.title {
    color: #005f73;
}
</style>
""", unsafe_allow_html=True)

# Load models
nlp = spacy.load("en_core_sci_sm")
model = SentenceTransformer('all-MiniLM-L6-v2')

ADE_keywords = ["pain", "fever", "headache"]
severity_words = ["mild", "moderate", "severe"]

# Title
st.markdown("<h1 class='title'> ADEGuard</h1>", unsafe_allow_html=True)
st.markdown("### AI-powered Adverse Drug Event Detection System")

# Input box
text = st.text_area("Enter patient symptom description", height=150)

if st.button("🔍 Analyze"):

    doc = nlp(text)

    col1, col2 = st.columns(2)

    # ---------------- ADE + Severity ----------------
    with col1:
        st.subheader("ADEs & Severity")

        symptoms = []
        clean_symptoms = []

        for ent in doc.ents:
            if any(word in ent.text.lower() for word in ADE_keywords):

                severity = "unknown"

                for word in severity_words:
                    if word in ent.text.lower():
                        severity = word

                if severity == "unknown":
                    start = ent.start
                    for i in range(max(0, start-2), start):
                        if doc[i].text.lower() in severity_words:
                            severity = doc[i].text.lower()

                st.markdown(f"<div class='card'>🧠 <b>{ent.text}</b> → {severity}</div>", unsafe_allow_html=True)

                symptoms.append(ent.text)

                base = ent.text.lower()
                for word in severity_words:
                    base = base.replace(word, "").strip()

                clean_symptoms.append(base)

    # ---------------- Drug ----------------
    with col2:
        st.subheader("Detected Drug")

        found = False
        for ent in doc.ents:
            if "vaccine" in ent.text.lower() or "pfizer" in ent.text.lower():
                st.markdown(f"<div class='card'>💉 {ent.text}</div>", unsafe_allow_html=True)
                found = True

        if not found:
            st.markdown("<div class='card'>No drug detected</div>", unsafe_allow_html=True)

    # ---------------- Clustering ----------------
    st.subheader("Symptom Clusters")

    expanded = []
    for s in clean_symptoms:
        expanded.append(s)
        expanded.append("mild " + s)
        expanded.append("severe " + s)

    expanded = list(set(expanded))

    embeddings = model.encode(expanded)

    clusterer = hdbscan.HDBSCAN(min_cluster_size=2, min_samples=1)
    labels = clusterer.fit_predict(embeddings)

    cluster_dict = {}

    for symptom, label in zip(expanded, labels):
        cluster_dict.setdefault(label, []).append(symptom)

    for cluster, items in cluster_dict.items():
        st.markdown(f"### 🔹 Cluster {cluster}")
        for item in items:
            st.markdown(f"<div class='card'>{item}</div>", unsafe_allow_html=True)