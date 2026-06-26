import math
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel

app = FastAPI()

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_methods=["*"],
    allow_headers=["*"],
)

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
        "description": "An infection that inflames air sacs in one or both lungs, which may fill with fluid.",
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
        "description": "A condition where you lack enough healthy red blood cells to carry oxygen to your tissues.",
        "severity": "Moderate",
        "prevention": ["Iron-rich diet", "Vitamin B12 supplements", "Regular health checkups"],
    },
]

# ── IDF: rare symptoms carry more weight ──────────────────────────────────────

def build_idf(diseases: list[dict]) -> dict[str, float]:
    total = len(diseases)
    symptom_doc_count: dict[str, int] = {}
    for disease in diseases:
        for symptom in set(disease["symptoms"]):
            symptom_doc_count[symptom] = symptom_doc_count.get(symptom, 0) + 1
    return {
        symptom: math.log((total + 1) / (count + 1)) + 1.0
        for symptom, count in symptom_doc_count.items()
    }

IDF = build_idf(DISEASES)

# ── Synonym normalizer ────────────────────────────────────────────────────────

SYNONYMS: dict[str, str] = {
    "high fever": "fever", "mild fever": "fever", "temperature": "fever",
    "muscle pain": "body pain", "muscle ache": "body pain", "body ache": "body pain",
    "myalgia": "body pain", "joint ache": "joint pain",
    "dry cough": "cough", "wet cough": "cough", "persistent cough": "cough",
    "breathlessness": "shortness of breath", "difficulty breathing": "shortness of breath",
    "tiredness": "fatigue", "weakness": "fatigue", "lethargy": "fatigue", "exhaustion": "fatigue",
    "severe headache": "headache", "mild headache": "headache",
    "vomiting": "nausea", "feeling sick": "nausea",
    "skin rash": "rash", "rashes": "rash",
    "blurry vision": "blurred vision",
    "increased thirst": "excessive thirst",
    "frequent pee": "frequent urination",
    "losing weight": "weight loss",
    "chest tightness": "chest pain", "chest discomfort": "chest pain",
    "light sensitivity": "sensitivity to light",
    "blocked nose": "runny nose", "stuffy nose": "runny nose",
}

def normalize(symptom: str) -> str:
    s = symptom.lower().strip()
    return SYNONYMS.get(s, s)

# ── TF-IDF scoring ────────────────────────────────────────────────────────────

def tfidf_score(patient_symptoms: list[str], disease: dict) -> float:
    disease_symptoms = set(disease["symptoms"])
    matched = [s for s in patient_symptoms if s in disease_symptoms]
    if not matched:
        return 0.0
    matched_weight = sum(IDF.get(s, 1.0) for s in matched)
    max_weight = sum(IDF.get(s, 1.0) for s in disease_symptoms)
    recall = matched_weight / max_weight
    precision = len(matched) / len(patient_symptoms)
    if recall + precision == 0:
        return 0.0
    return 2 * (recall * precision) / (recall + precision)

def to_confidence(score: float, rank: int) -> int:
    if score <= 0:
        return 0
    shifted = (score - 0.35) * 10
    sigmoid = 1 / (1 + math.exp(-shifted))
    confidence = 20 + sigmoid * 76
    confidence -= rank * 4
    return max(20, min(96, round(confidence)))

def predict_diseases(raw_symptoms: list[str]) -> list[dict]:
    patient_symptoms = list({normalize(s) for s in raw_symptoms})
    scored = [
        (disease, tfidf_score(patient_symptoms, disease))
        for disease in DISEASES
    ]
    scored = [(d, s) for d, s in scored if s > 0]
    scored.sort(key=lambda x: x[1], reverse=True)
    return [
        {"disease": disease, "confidence": to_confidence(score, rank)}
        for rank, (disease, score) in enumerate(scored[:3])
        if to_confidence(score, rank) >= 20
    ]

# ── Endpoints ─────────────────────────────────────────────────────────────────

class PredictRequest(BaseModel):
    symptoms: list[str]

@app.get("/")
def home():
    return {"status": "running"}

@app.get("/diseases")
def get_diseases():
    return {"diseases": DISEASES}

@app.get("/symptoms")
def get_symptoms():
    all_symptoms: set[str] = set()
    for disease in DISEASES:
        for symptom in disease["symptoms"]:
            all_symptoms.add(symptom)
    for canonical in SYNONYMS.values():
        all_symptoms.add(canonical)
    return {"symptoms": sorted(all_symptoms)}

@app.post("/predict")
def predict(data: PredictRequest):
    if not data.symptoms:
        return {"predictions": []}
    return {"predictions": predict_diseases(data.symptoms)}