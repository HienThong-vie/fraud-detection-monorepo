"""Where every file lives in the monorepo. All ML code asks this module for a folder instead of building
paths by hand, so the layout is defined in one place.

Layout:
  ml_core/                    shared code for the eight datasets (this folder)
    training/                 training, search and clustering scripts. It also holds the modules that the
                              saved models import by name (upgrade_support, supervised_support, clustering),
                              so those files must keep their names and this folder must be on sys.path.
    utils/                    prediction worker, verification and evidence scripts
    dashboard/                the single-page dashboard served by app.py
  projects/<dataset>/         everything that belongs to one dataset
    configs/training.json     settings of the dataset's own package
    data/raw/                 original downloaded files (not in Git)
    data/prepared/            prepared tables and caches (not in Git)
    data/final/               final-model data export: dictionary + manifest (the CSV is not in Git)
    models/<package>/         the dataset's own Python package (runs in its own process, see utils/runtime.py)
    models/checkpoints/       production model and model card
    results/                  experiment outputs: reports, charts, verification files, candidate models
    examples/                 example records for the API and dashboard
  configs/                    registries shared by all datasets (datasets_registry.json, final_models.json)
"""
from pathlib import Path

CORE = Path(__file__).resolve().parent
REPO = CORE.parent
CONFIGS = REPO / 'configs'
PROJECTS = REPO / 'projects'
TRAINING = CORE / 'training'
UTILS = CORE / 'utils'
DASHBOARD = CORE / 'dashboard'
REGISTRY = CONFIGS / 'datasets_registry.json'
FINAL_MODELS = CONFIGS / 'final_models.json'
MATPLOTLIB_CACHE = REPO / '.cache' / 'matplotlib'
# optional progress files of whole-suite training runs, shown by the dashboard when present
# (was experiment_suite/evaluation/<experiment>/status.json; no script in this repo writes them)
RUN_STATUS = REPO / '.cache' / 'run_status'


def project(dataset):
    """Folder of one dataset project."""
    return PROJECTS / dataset


def models(dataset):
    """Folder holding the dataset's own package; put it on sys.path to import that package."""
    return project(dataset) / 'models'


def checkpoints(dataset):
    """Production model, model card and the balanced-experiment model of a dataset."""
    return models(dataset) / 'checkpoints'


def results(dataset):
    """Experiment outputs of a dataset (one sub-folder per experiment version)."""
    return project(dataset) / 'results'


def raw_data(dataset):
    """Original downloaded files of a dataset."""
    return project(dataset) / 'data' / 'raw'


def prepared_data(dataset):
    """Prepared tables and caches of a dataset."""
    return project(dataset) / 'data' / 'prepared'


def final_data(dataset):
    """Final-model data export of a dataset (CSV + dictionary + manifest)."""
    return project(dataset) / 'data' / 'final'


def examples(dataset):
    """Example records of a dataset."""
    return project(dataset) / 'examples'


def training_config(dataset):
    """configs/training.json of the dataset's own package."""
    return project(dataset) / 'configs' / 'training.json'


def from_repo(relative):
    """Resolve a path stored relative to the repository root (as in configs/final_models.json)."""
    return REPO / relative


def relative_to_repo(path):
    """Inverse of from_repo, used when a path is written into a registry."""
    return Path(path).resolve().relative_to(REPO).as_posix()
