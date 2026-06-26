import os
import random
import pickle
import pandas as pd
from sklearn.ensemble import RandomForestClassifier
from sklearn.preprocessing import LabelEncoder
from sklearn.model_selection import train_test_split
from sklearn.metrics import classification_report, accuracy_score

DATASET_PATH = "Data/disease_dataset.csv"
MODEL_PATH   = "model/disease_model.pkl"

SAMPLES_PER_DISEASE = 40   
MIN_SYMPTOMS        = 1    
RANDOM_SEED          = 42


def augment_dataset(df: pd.DataFrame, symptom_cols: list[str]) -> pd.DataFrame:
    """
    The raw CSV has exactly one row per disease, with ALL of its symptoms marked.
    Real patients usually report only some of a disease's symptoms, so the model
    needs to see partial combinations during training — not just the "textbook,
    every symptom present" case it would otherwise only ever learn from.

    This keeps each disease's original full-symptom row, then adds
    SAMPLES_PER_DISEASE synthetic rows built from random subsets of that
    disease's symptoms, all labeled with the same disease name.
    """
    rng = random.Random(RANDOM_SEED)
    rows = []

    for _, row in df.iterrows():
        active = [s for s in symptom_cols if row[s] == 1]
        if not active:
            continue

        # Original "all symptoms present" example
        rows.append({**{s: int(s in active) for s in symptom_cols}, "name": row["name"]})

        # Random partial-symptom variations
        for _ in range(SAMPLES_PER_DISEASE):
            k = rng.randint(min(MIN_SYMPTOMS, len(active)), len(active))
            chosen = set(rng.sample(active, k))
            rows.append({**{s: int(s in chosen) for s in symptom_cols}, "name": row["name"]})

    return pd.DataFrame(rows)


def train():
    # ── Load CSV ──────────────────────────────────────────────────────────────
    df = pd.read_csv(DATASET_PATH)
    print(f"📂 Loaded dataset: {df.shape[0]} rows, {df.shape[1]} columns")

    meta_cols    = ["name", "description", "severity", "prevention"]
    symptom_cols = [c for c in df.columns if c not in meta_cols]

    # ── Augment: generate partial-symptom training examples ───────────────────
    augmented = augment_dataset(df, symptom_cols)
    print(f"🧬 Augmented to {augmented.shape[0]} training rows "
          f"({SAMPLES_PER_DISEASE + 1} per disease, partial symptom subsets)")

    X = augmented[symptom_cols].values
    y = augmented["name"].values

    # Encode disease names → integers
    le = LabelEncoder()
    y_encoded = le.fit_transform(y)

    # ── Split ─────────────────────────────────────────────────────────────────
    # stratify=y_encoded keeps every disease represented in both train and test —
    # safe now that augmentation gives each disease many examples instead of just one.
    X_train, X_test, y_train, y_test = train_test_split(
        X, y_encoded, test_size=0.2, random_state=RANDOM_SEED, stratify=y_encoded
    )

    # ── Train ─────────────────────────────────────────────────────────────────
    clf = RandomForestClassifier(n_estimators=200, random_state=RANDOM_SEED)
    clf.fit(X_train, y_train)
    print("✅ Model trained")

    # ── Evaluate ──────────────────────────────────────────────────────────────
    y_pred = clf.predict(X_test)
    acc    = accuracy_score(y_test, y_pred)
    print(f"\n🎯 Test accuracy: {acc * 100:.1f}%")
    print("\nClassification report:")

    present_labels = sorted(set(y_test))
    present_names  = le.inverse_transform(present_labels)

    print(classification_report(
        y_test,
        y_pred,
        labels=present_labels,
        target_names=present_names,
        zero_division=0,
    ))

    # ── Persist ───────────────────────────────────────────────────────────────
    os.makedirs(os.path.dirname(MODEL_PATH), exist_ok=True)

    bundle = {
        "model":         clf,
        "label_encoder": le,
        "symptom_cols":  symptom_cols,
        "disease_meta":  build_meta(df, symptom_cols),
    }

    with open(MODEL_PATH, "wb") as f:
        pickle.dump(bundle, f)

    print(f"\n💾 Model saved → {MODEL_PATH}")


def build_meta(df: pd.DataFrame, symptom_cols: list[str]) -> dict:
    """
    Built from the ORIGINAL (non-augmented) rows — gives each disease's full,
    canonical symptom list for display/metadata purposes. Not used for training.
    """
    meta = {}
    for _, row in df.iterrows():
        active_symptoms = [s for s in symptom_cols if row[s] == 1]
        meta[row["name"]] = {
            "name":        row["name"],
            "description": row["description"],
            "severity":    row["severity"],
            "prevention":  row["prevention"].split("|"),
            "symptoms":    active_symptoms,
        }
    return meta


if __name__ == "__main__":
    train()