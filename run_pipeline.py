"""Master script: run the ETL, then the performance metrics.

Run:  python run_pipeline.py
"""
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent
STEPS = ["etl_pipeline.py", "compute_metrics.py"]


def main():
    """Run each step in order and stop at the first failure."""
    for step in STEPS:
        print(f"--- {step} ---", flush=True)
        result = subprocess.run([sys.executable, str(ROOT / "scripts" / step)])
        if result.returncode:
            sys.exit(f"{step} failed")
    print("Pipeline finished")


if __name__ == "__main__":
    main()
