"""Dashboard and API for the handbook project only.

Run from the repository root:  python projects/handbook/app.py   then open http://127.0.0.1:8050/
It serves the shared app (ml_core/app.py), limited to this dataset through FRAUD_SUITE_DATASETS.
python run_dashboards.py (repository root) serves all eight datasets instead.
"""
import importlib.util
import os
from pathlib import Path

os.environ['FRAUD_SUITE_DATASETS'] = 'handbook'
SHARED_APP = Path(__file__).resolve().parents[2] / 'ml_core' / 'app.py'
# Loaded by file path: this file is also called app.py, so a plain "import app" could find itself.
spec = importlib.util.spec_from_file_location('ml_core_app', SHARED_APP)
shared = importlib.util.module_from_spec(spec)
spec.loader.exec_module(shared)
app = shared.app

if __name__ == '__main__':
    import uvicorn
    uvicorn.run(app, host='127.0.0.1', port=8050)
