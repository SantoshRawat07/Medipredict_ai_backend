import pickle
import webbrowser
import numpy as np

MODEL_PATH    = "model/disease_model.pkl"
FRONTEND_URL  = "http://localhost:8080"   
# ── Sample test cases ─────────────────────────────────────────────────────────
TEST_CASES = [
    {
        "label":    "Influenza",
        "symptoms": ["fever", "cough", "fatigue", "body pain", "headache", "chills"],
    },
    {
        "label":    "Dengue",
        "symptoms": ["fever", "headache", "joint pain", "rash", "nausea"],
    },
    {
        "label":    "Diabetes",
        "symptoms": ["excessive thirst", "frequent urination", "blurred vision"],
    },
    {
        "label":    "Asthma",
        "symptoms": ["wheezing", "shortness of breath", "chest pain"],
    },
    {
        "label":    "Migraine",
        "symptoms": ["headache", "nausea", "dizziness", "sensitivity to light"],
    },
]


def load_bundle():
    with open(MODEL_PATH, "rb") as f:
        return pickle.load(f)


def symptoms_to_vector(symptoms: list[str], symptom_cols: list[str]) -> np.ndarray:
    vec = np.zeros(len(symptom_cols), dtype=int)
    for i, col in enumerate(symptom_cols):
        if col in symptoms:
            vec[i] = 1
    return vec.reshape(1, -1)


def run_tests():
    bundle       = load_bundle()
    clf          = bundle["model"]
    le           = bundle["label_encoder"]
    symptom_cols = bundle["symptom_cols"]
    disease_meta = bundle["disease_meta"]

    print("=" * 60)
    print("  Disease Prediction Model — Test Suite")
    print("=" * 60)

    passed = 0
    for tc in TEST_CASES:
        vec   = symptoms_to_vector(tc["symptoms"], symptom_cols)
        proba = clf.predict_proba(vec)[0]           # confidence per class
        top3  = proba.argsort()[::-1][:3]           # top-3 class indices

        predicted_name = le.inverse_transform([top3[0]])[0]
        correct        = predicted_name == tc["label"]
        if correct:
            passed += 1

        print(f"\n🧪 Test: {tc['label']}")
        print(f"   Symptoms : {', '.join(tc['symptoms'])}")
        print(f"   Expected : {tc['label']}")
        print(f"   Predicted: {predicted_name}  {'✅' if correct else '❌'}")
        print("   Top 3 predictions:")
        for rank, idx in enumerate(top3):
            name       = le.inverse_transform([idx])[0]
            confidence = min(96, round(20 + proba[idx] * 76))
            meta       = disease_meta.get(name, {})
            print(f"     #{rank+1} {name:20s}  {confidence}%  [{meta.get('severity', '?')}]")

    print("\n" + "=" * 60)
    print(f"  Results: {passed}/{len(TEST_CASES)} passed")
    print("=" * 60)

    # ── Open frontend ─────────────────────────────────────────────────────────
    print(f"\n🌐 Opening frontend → {FRONTEND_URL}")
    webbrowser.open(FRONTEND_URL)


if __name__ == "__main__":
    run_tests()