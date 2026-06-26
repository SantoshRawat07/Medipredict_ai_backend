import os
import pickle
import pandas as pd
from sklearn.ensemble import RandomForestClassifier
from sklearn.preprocessing import LabelEncoder
from sklearn.model_selection import train_test_split
from sklearn.metrics import classification_report, accuracy_score

DATASET_PATH = "Data/disease_dataset.csv"
MODEL_PATH   = "model/disease_model.pkl"


def train():
    # ── Load CSV ──────────────────────────────────────────────────────────────
    df = pd.read_csv(DATASET_PATH)
    print(f"📂 Loaded dataset: {df.shape[0]} rows, {df.shape[1]} columns")

    meta_cols    = ["name", "description", "severity", "prevention"]
    symptom_cols = [c for c in df.columns if c not in meta_cols]

    X = df[symptom_cols].values
    y = df["name"].values

    # Encode disease names → integers
    le = LabelEncoder()
    y_encoded = le.fit_transform(y)

    # ── Split ─────────────────────────────────────────────────────────────────
    X_train, X_test, y_train, y_test = train_test_split(
        X, y_encoded, test_size=0.2, random_state=42
    )

    # ── Train ─────────────────────────────────────────────────────────────────
    clf = RandomForestClassifier(n_estimators=200, random_state=42)
    clf.fit(X_train, y_train)
    print("✅ Model trained")

    # ── Evaluate ──────────────────────────────────────────────────────────────
    y_pred = clf.predict(X_test)
    acc    = accuracy_score(y_test, y_pred)
    print(f"\n🎯 Test accuracy: {acc * 100:.1f}%")
    print("\nClassification report:")

    # ── FIX: use labels= to match only classes present in y_test ──────────────
    present_labels     = sorted(set(y_test))                      # indices present in test set
    present_names      = le.inverse_transform(present_labels)     # their disease names

    print(classification_report(
        y_test,
        y_pred,
        labels=present_labels,          # ← only score classes that appear in y_test
        target_names=present_names,     # ← matching names for those classes
        zero_division=0,
    ))

    # ── Persist ───────────────────────────────────────────────────────────────
    os.makedirs(os.path.dirname(MODEL_PATH), exist_ok=True)

    bundle = {
        "model":         clf,
        "label_encoder": le,
        "symptom_cols":  symptom_cols,
        "disease_meta":  build_meta(df),
    }

    with open(MODEL_PATH, "wb") as f:
        pickle.dump(bundle, f)

    print(f"\n💾 Model saved → {MODEL_PATH}")


def build_meta(df: pd.DataFrame) -> dict:
    meta      = {}
    meta_cols = ["name", "description", "severity", "prevention"]
    symptom_cols = [c for c in df.columns if c not in meta_cols]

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