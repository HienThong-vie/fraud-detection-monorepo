from __future__ import annotations

import json

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "projects" / "elliptic" / "models"))
from fraudbench.config import PROJECT_ROOT, load_config  # noqa: E402
from fraudbench.data import load_splits

if __name__ == "__main__":
    config = load_config(PROJECT_ROOT / "configs" / "training.json")
    splits, _ = load_splits(config)
    example = splits["test"][0].iloc[0].to_dict()
    destination = PROJECT_ROOT / "examples" / "sample_transaction.json"
    destination.write_text(json.dumps(example, indent=2), encoding="utf-8")
    print(f"Saved {destination}")
