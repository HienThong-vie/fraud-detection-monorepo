"""Common paths and isolated execution for dataset-specific Python packages."""
from pathlib import Path
import json
import os
import subprocess
import sys

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))  # ml_core/, where paths.py lives
import paths  # noqa: E402

def datasets():
    """Dataset registry read from configs/datasets_registry.json. When FRAUD_SUITE_DATASETS is set
    (comma-separated names) only those datasets are served; projects/<dataset>/app.py uses this."""
    registry = json.loads(paths.REGISTRY.read_text())
    only = os.environ.get('FRAUD_SUITE_DATASETS')
    return {name: entry for name, entry in registry.items() if not only or name in only.split(',')}

def pipeline(dataset):
    """Folder holding a dataset's own package (projects/<dataset>/models); unknown names are rejected."""
    if dataset not in datasets():
        raise ValueError('Unknown dataset: '+dataset)
    return paths.models(dataset)

def execute(dataset, arguments, payload=None):
    """Run a script in a separate Python process with the dataset's own package on the path; return its
    output or raise with the error. ml_core/training is on the path too, because saved models import
    upgrade_support, supervised_support and clustering from there."""
    directory = pipeline(dataset)
    env = dict(os.environ, PYTHONPATH=os.pathsep.join([str(directory),str(paths.TRAINING)]), MPLCONFIGDIR=str(paths.MATPLOTLIB_CACHE))
    result = subprocess.run([sys.executable,*arguments],cwd=paths.project(dataset),env=env,input=json.dumps(payload),text=True,capture_output=True)
    if result.returncode:
        raise RuntimeError(result.stderr[-4000:] or result.stdout[-4000:])
    return result.stdout

def predict(dataset, records, variant='selected', fpr_budget=.05, threshold_policy='point', review_capacity=None):
    """Score records with the chosen model version, FPR budget and policy through worker.py."""
    if variant not in ('selected','production','balanced','supervised','priority','fitting','features'):
        raise ValueError('Unknown model variant')
    output = execute(dataset,[str(paths.UTILS/'worker.py'),dataset,variant,str(fpr_budget),
                              threshold_policy,str(review_capacity) if review_capacity is not None else 'none'],records)
    return json.loads(output)
