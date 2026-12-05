"""Only independently verified fitting experiments are exposed for prediction."""
from pathlib import Path
import json
import sys

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))  # ml_core/, where paths.py lives
import paths  # noqa: E402


def fitting_ready(dataset):
    """True when experiment v3 finished and passed its verification."""
    folder = paths.results(dataset) / 'fit_balance_v3'
    marker = folder / 'verification.json'
    return ((folder / 'report.json').is_file() and marker.is_file()
            and json.loads(marker.read_text()).get('status') == 'passed')


def test_shift_warning(row):
    """Warning text when test AP falls more than 0.10 below validation AP (an exploratory drift signal, not a
    selection rule)."""
    if row['validation']['pr_auc'] - row['test']['pr_auc'] > .10:
        return ('Large validation-to-test AP drop: investigate temporal/prevalence changes. '
                'This is an exploratory diagnostic, not a model-selection rule.')
    return ''


def features_ready(dataset):
    """True when experiment v4 finished and passed its verification."""
    folder = paths.results(dataset) / 'feature_policy_v4'
    marker = folder / 'verification.json'
    return ((folder / 'report.json').is_file() and marker.is_file()
            and json.loads(marker.read_text()).get('status') == 'passed')
