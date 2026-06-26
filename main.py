import subprocess
import sys
import os

# Project root — assumes main.py lives alongside Data/, training/, and api/
BASE_DIR = os.path.dirname(os.path.abspath(__file__))
DATASET_PATH = os.path.join(BASE_DIR, "Data", "disease_dataset.csv")


def run_step(label: str, cmd: list[str]) -> None:
    print(f"\n{'─' * 50}")
    print(f"  {label}")
    print(f"{'─' * 50}")
    result = subprocess.run(cmd, cwd=BASE_DIR)
    if result.returncode != 0:
        print(f"❌ Step failed: {label}")
        sys.exit(result.returncode)


def main() -> None:
    # Dataset is added manually — no generation step here.
    if not os.path.isfile(DATASET_PATH):
        print(f"❌ Dataset not found at: {DATASET_PATH}")
        print("   Add your disease_dataset.csv there before running main.py.")
        sys.exit(1)

    # 1. Train the model
    run_step("Step 1 — Train model", [sys.executable, "training/train.py"])

    # 2. Test the model
    run_step("Step 2 — Test model", [sys.executable, "training/test.py"])

    print("\n✅ Pipeline complete. Starting API server…\n")

    # 3. Start the FastAPI backend
    subprocess.run(
        [
            sys.executable, "-m", "uvicorn",
            "api.app:app",
            "--reload",
            "--port", "8000",
        ],
        cwd=BASE_DIR,
    )


if __name__ == "__main__":
    main()