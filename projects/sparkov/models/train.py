from pathlib import Path
import subprocess
import sys

if __name__ == "__main__":
    root = Path(__file__).resolve().parents[3] / "ml_core"
    subprocess.run([sys.executable, "training/fit_balance_search.py", "--dataset", "sparkov"], cwd=root, check=True)
