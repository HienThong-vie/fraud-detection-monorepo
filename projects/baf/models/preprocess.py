from __future__ import annotations

import json
import os
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
# project folders; this file sits in projects/<dataset>/models/ (was utils/paths.py of the old layout)
CHECKPOINT = ROOT / "models" / "checkpoints"
CONFIG = ROOT / "configs" / "training.json"
DATASET_RAW = ROOT / "data" / "raw"
EVALUATION_RESULTS = ROOT / "results" / "legacy"
PREPROCESSED_DF = ROOT / "data" / "prepared"


def main() -> None:
    environment = os.environ.copy()
    environment["PYTHONPATH"] = os.pathsep.join(
        [str(ROOT / "models"), environment.get("PYTHONPATH", "")]
    )
    subprocess.run(
        [
            sys.executable,
            "-m",
            "ai4cyber.profiling",
            "--data-dir",
            str(DATASET_RAW),
            "--config",
            str(CONFIG),
            "--output",
            str(EVALUATION_RESULTS / "profiling"),
        ],
        check=True,
        env=environment,
    )
    files = sorted(PREPROCESSED_DF.glob("*.csv.gz"))
    manifest = {
        "purpose": "Train-ready sampled BAF dataframes",
        "files": [
            {"name": path.name, "size_bytes": path.stat().st_size}
            for path in files
            if path.exists()
        ],
    }
    (PREPROCESSED_DF / "manifest.json").write_text(
        json.dumps(manifest, indent=2), encoding="utf-8"
    )


if __name__ == "__main__":
    main()

