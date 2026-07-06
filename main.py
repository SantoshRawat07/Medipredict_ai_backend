import subprocess
import sys
import os

BASE_DIR = os.path.dirname(os.path.abspath(__file__))


def run_step(label: str, cmd: list[str]) -> None:
    print(f"\n{'─' * 50}")
    print(f"  {label}")
    print(f"{'─' * 50}")
    result = subprocess.run(cmd, cwd=BASE_DIR)
    if result.returncode != 0:
        print(f"❌ Step failed: {label}")
        sys.exit(result.returncode)


def main() -> None:
    # 1. Generate the CSV from disease definitions
    run_step("Step 1 — Generate dataset CSV", [sys.executable, "disease_data.py"])

    # 2. Train the model on the generated CSV
    run_step("Step 2 — Train model", [sys.executable, "training/train.py"])

    # 3. Test the trained model
    run_step("Step 3 — Test model", [sys.executable, "training/test.py"])

    print("\n✅ Pipeline complete. Starting API server…\n")

    # 4. Start the FastAPI backend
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