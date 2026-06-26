import csv
import os

DISEASES = [
    {
        "name": "Influenza",
        "symptoms": ["fever", "cough", "fatigue", "body pain", "headache", "chills"],
        "description": "A contagious respiratory illness caused by influenza viruses.",
        "severity": "Moderate",
        "prevention": ["Annual flu vaccine", "Frequent hand washing", "Rest and hydration"],
    },
    {
        "name": "Malaria",
        "symptoms": ["fever", "chills", "sweating", "headache", "nausea", "fatigue"],
        "description": "A serious mosquito-borne disease caused by Plasmodium parasites.",
        "severity": "High",
        "prevention": ["Use mosquito nets", "Antimalarial medication", "Avoid stagnant water"],
    },
    {
        "name": "Dengue",
        "symptoms": ["fever", "headache", "joint pain", "rash", "nausea", "body pain"],
        "description": "A mosquito-borne viral infection causing severe flu-like illness.",
        "severity": "High",
        "prevention": ["Eliminate standing water", "Use repellents", "Wear long sleeves"],
    },
    {
        "name": "Diabetes",
        "symptoms": ["excessive thirst", "frequent urination", "fatigue", "blurred vision", "weight loss"],
        "description": "A chronic condition where the body cannot properly regulate blood sugar levels.",
        "severity": "High",
        "prevention": ["Healthy diet", "Regular exercise", "Weight management"],
    },
    {
        "name": "Tuberculosis",
        "symptoms": ["cough", "weight loss", "night sweats", "fatigue", "chest pain", "fever"],
        "description": "A serious bacterial infection primarily affecting the lungs.",
        "severity": "High",
        "prevention": ["BCG vaccination", "Good ventilation", "Avoid prolonged exposure"],
    },
    {
        "name": "Asthma",
        "symptoms": ["wheezing", "shortness of breath", "chest pain", "cough", "fatigue"],
        "description": "A chronic respiratory condition causing airway inflammation and narrowing.",
        "severity": "Moderate",
        "prevention": ["Avoid triggers", "Use prescribed inhalers", "Monitor air quality"],
    },
    {
        "name": "Typhoid",
        "symptoms": ["fever", "headache", "fatigue", "nausea", "body pain", "weight loss"],
        "description": "A bacterial infection caused by Salmonella Typhi spread through contaminated food and water.",
        "severity": "High",
        "prevention": ["Safe drinking water", "Typhoid vaccination", "Strict food hygiene"],
    },
    {
        "name": "Common Cold",
        "symptoms": ["cough", "headache", "fatigue", "fever", "sneezing", "runny nose"],
        "description": "A mild viral infection of the upper respiratory tract.",
        "severity": "Low",
        "prevention": ["Wash hands frequently", "Avoid close contact with sick people", "Stay hydrated"],
    },
    {
        "name": "Migraine",
        "symptoms": ["headache", "nausea", "dizziness", "fatigue", "sensitivity to light"],
        "description": "A neurological disorder causing recurrent severe headaches often with nausea.",
        "severity": "Moderate",
        "prevention": ["Regular sleep schedule", "Stay hydrated", "Identify and avoid personal triggers"],
    },
    {
        "name": "Pneumonia",
        "symptoms": ["fever", "cough", "chest pain", "shortness of breath", "fatigue", "chills"],
        "description": "An infection that inflames air sacs in one or both lungs.",
        "severity": "High",
        "prevention": ["Pneumococcal vaccination", "Avoid smoking", "Wash hands regularly"],
    },
    {
        "name": "Hypertension",
        "symptoms": ["headache", "dizziness", "chest pain", "shortness of breath", "fatigue"],
        "description": "A chronic condition where blood pressure in the arteries is persistently elevated.",
        "severity": "High",
        "prevention": ["Reduce salt intake", "Regular exercise", "Limit alcohol and quit smoking"],
    },
    {
        "name": "Anemia",
        "symptoms": ["fatigue", "dizziness", "shortness of breath", "headache", "weight loss"],
        "description": "A condition where you lack enough healthy red blood cells to carry oxygen.",
        "severity": "Moderate",
        "prevention": ["Iron-rich diet", "Vitamin B12 supplements", "Regular health checkups"],
    },
]

# Collect all unique symptoms across all diseases
ALL_SYMPTOMS = sorted({
    symptom
    for disease in DISEASES
    for symptom in disease["symptoms"]
})


def generate_csv(output_path: str = "Data/disease_dataset.csv"):
    os.makedirs(os.path.dirname(output_path), exist_ok=True)

    # Each row = one disease
    # Columns: name, description, severity, prevention (joined), then one column per symptom (0/1)
    fieldnames = ["name", "description", "severity", "prevention"] + ALL_SYMPTOMS

    with open(output_path, "w", newline="", encoding="utf-8") as f:
        writer = csv.DictWriter(f, fieldnames=fieldnames)
        writer.writeheader()

        for disease in DISEASES:
            symptom_flags = {s: (1 if s in disease["symptoms"] else 0) for s in ALL_SYMPTOMS}
            row = {
                "name":        disease["name"],
                "description": disease["description"],
                "severity":    disease["severity"],
                "prevention":  "|".join(disease["prevention"]),
                **symptom_flags,
            }
            writer.writerow(row)

    print(f"✅ Dataset written → {output_path}  ({len(DISEASES)} diseases, {len(ALL_SYMPTOMS)} symptom columns)")


if __name__ == "__main__":
    generate_csv()