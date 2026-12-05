from pathlib import Path
import subprocess
import sys

if __name__ == "__main__":
    root = Path(__file__).resolve().parents[3] / "ml_core"
    subprocess.run([sys.executable, "training/priority_search.py", "--dataset", "handbook"], cwd=root, check=True)
