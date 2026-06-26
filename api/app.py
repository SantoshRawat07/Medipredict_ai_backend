import os
import pickle

import numpy as np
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

# ── Load the trained model bundle at startup ──────────────────────────────────
BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
MODEL_PATH = os.path.join(BASE_DIR, "model", "disease_model.pkl")

try:
    with open(MODEL_PATH, "rb") as f:
        _bundle = pickle.load(f)
except FileNotFoundError as exc:
    raise RuntimeError(
        f"Trained model not found at {MODEL_PATH}. "
        "Run `python main.py` (or training/train.py) to generate it before starting the API."
    ) from exc

MODEL = _bundle["model"]
LABEL_ENCODER = _bundle["label_encoder"]
SYMPTOM_COLS = _bundle["symptom_cols"]
DISEASE_META = _bundle["disease_meta"]

# Map a cleaned symptom string -> its index in the model's input vector
_COL_INDEX = {col.strip().lower(): i for i, col in enumerate(SYMPTOM_COLS)}

# ── Synonym normalizer (loose phrasing -> canonical symptom name) ────────────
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
    s = symptom.strip().lower()
    return SYNONYMS.get(s, s)


def symptoms_to_vector(raw_symptoms: list[str]) -> tuple[np.ndarray, bool]:
    vec = np.zeros(len(SYMPTOM_COLS), dtype=int)
    matched_any = False
    for raw in raw_symptoms:
        idx = _COL_INDEX.get(normalize(raw))
        if idx is not None:
            vec[idx] = 1
            matched_any = True
    return vec.reshape(1, -1), matched_any


def predict_diseases(raw_symptoms: list[str], top_n: int = 3) -> list[dict]:
    vec, matched_any = symptoms_to_vector(raw_symptoms)
    if not matched_any:
        return []

    proba = MODEL.predict_proba(vec)[0]
    top_idx = proba.argsort()[::-1][:top_n]

    results = []
    for idx in top_idx:
        prob = float(proba[idx])
        if prob <= 0:
            continue
        name = LABEL_ENCODER.inverse_transform([idx])[0]
        meta = DISEASE_META.get(name, {})
        results.append({
            "disease": {
                "name": name,
                "symptoms": meta.get("symptoms", []),
                "description": meta.get("description", ""),
                "severity": meta.get("severity", ""),
                "prevention": meta.get("prevention", []),
            },
            "confidence": round(prob * 100),
        })
    return results


# ── Endpoints ─────────────────────────────────────────────────────────────────

class PredictRequest(BaseModel):
    symptoms: list[str]


@app.get("/")
def home():
    return {"status": "running"}


@app.get("/diseases")
def get_diseases():
    return {"diseases": list(DISEASE_META.values())}


@app.get("/symptoms")
def get_symptoms():
    all_symptoms = {col.strip().lower() for col in SYMPTOM_COLS}
    all_symptoms |= set(SYNONYMS.keys())
    return {"symptoms": sorted(all_symptoms)}


@app.post("/predict")
def predict(data: PredictRequest):
    if not data.symptoms:
        return {"predictions": []}
    return {"predictions": predict_diseases(data.symptoms)}