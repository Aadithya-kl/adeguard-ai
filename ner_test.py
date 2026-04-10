import spacy

nlp = spacy.load("en_core_sci_sm")

text = "Patient experienced severe headache and mild fever after taking Pfizer vaccine with chest pain"

doc = nlp(text)

ADE_keywords = ["pain", "fever", "headache"]
severity_words = ["mild", "moderate", "severe"]

print("ADEs with Severity:")
print("-------------------")

for ent in doc.ents:
    if any(word in ent.text.lower() for word in ADE_keywords):

        severity = "unknown"

        # 1. Check inside entity text
        for word in severity_words:
            if word in ent.text.lower():
                severity = word

        # 2. If not found, check previous words
        if severity == "unknown":
            start = ent.start
            for i in range(max(0, start-2), start):
                if doc[i].text.lower() in severity_words:
                    severity = doc[i].text.lower()

        print(f"{ent.text} → {severity}")
print("\nDrugs:")
print("------")

for ent in doc.ents:
    if "vaccine" in ent.text.lower() or "pfizer" in ent.text.lower():
        print(ent.text)