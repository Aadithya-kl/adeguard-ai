export const mockAnalysisResult = {
    adverseEvents: [
        { id: 1, symptom: "Severe Nausea", severity: "Severe" },
        { id: 2, symptom: "Dizziness", severity: "Moderate" },
        { id: 3, symptom: "Mild Headache", severity: "Mild" },
    ],
    detectedDrugs: [
        { id: 1, name: "Ibuprofen" },
        { id: 2, name: "Lisinopril" }
    ],
    symptomClusters: [
        {
            id: 1,
            name: "Gastrointestinal",
            symptoms: ["Severe Nausea", "Stomach Cramps"]
        },
        {
            id: 2,
            name: "Neurological",
            symptoms: ["Dizziness", "Mild Headache"]
        }
    ]
};
