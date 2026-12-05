# Fraud Detection Handbook

A Python project for fraud-data analysis, supervised classification and exploratory clustering. It includes trained pipelines, a local dashboard, evaluation charts and reproducible training code.

## Features

- Four supervised classifiers: logistic regression, random forest, extra trees, xgboost.
- Separate MiniBatch K-means segmentation with training-only selection and seed-stability checks.
- Time-ordered data splits, validation-calibrated alert thresholds and saved model pipelines.
- FastAPI dashboard for predictions, metrics and downloadable evaluation files.

## Quick start

Run from the repository root; setup is described in the [main README](../../README.md).

```bash
conda env create -f environment.yml
conda activate fraudsuite
python projects/handbook/app.py
```

Open http://127.0.0.1:8050/. This serves the handbook project only; `python run_dashboards.py` serves all eight datasets. Saved models work without downloading the raw data. Use the example engineered record shown in the dashboard; raw transaction rows may require preprocessing.

In PyCharm, open the repository folder and select the `fraudsuite` conda environment as interpreter. Training uses Mac/Linux file locks; inference does not require them.

## Project structure

| Path (inside `projects/handbook/`) | Contents |
|---|---|
| `app.py` | Dashboard and API for this dataset only (`python projects/handbook/app.py`) |
| `models/handbook_fraud/` | Dataset-specific package: data loading, feature engineering and the original standalone pipeline |
| `models/train.py`, `models/cluster.py` | Launchers for the shared classification and clustering code in `ml_core/training/` |
| `models/preprocess.py`, `models/evaluate.py` | Original standalone preprocessing and metric commands |
| `models/checkpoints/` | Frozen production checkpoint (`production_model.joblib`) and its model card |
| `configs/` | Training configuration |
| `data/raw/` | Original downloaded files; excluded from Git |
| `data/prepared/` | Prepared tables written by the pipeline; excluded from Git |
| `data/final/` | Final-model data dictionary and checksum manifest; the exported CSV is excluded from Git |
| `results/` | Experiment outputs: saved pipelines, metrics, charts and model cards |
| `results/legacy/` | Outputs of the original standalone repository (earlier baselines) |
| `examples/` | Example records for the dashboard and API |
| `docs/` | Selected model, model cards, conda workflow and provenance |
| `scripts/handbook/` (repository root) | Download and utility scripts: download_handbook.py |
| `tests/projects/handbook/` (repository root) | Tests of this dataset's own package |

Shared code sits at the repository root: `ml_core/training/` (preprocessing, classification, clustering), `ml_core/app.py` and `ml_core/dashboard/` (API and dashboard), `ml_core/predict.py` (command-line scoring).

Small `__init__.py`, `.gitkeep` and launcher files support packaging or folder layout; the main implementation lives in the source and training modules.

## Classification results

Experiment: `priority_search_v2`. Selected model: **random_forest**. The table uses the 5% calibration-FPR headline operating point; actual later-period FPR can differ. 1% is secondary.

| Model | PR-AUC | Recall | FPR | Precision | F1 | ROC-AUC |
|---|---:|---:|---:|---:|---:|---:|
| logistic_regression | 0.5628 | 80.6% | 5.505% | 11.7% | 0.2041 | 0.9002 |
| random_forest | 0.7699 | 80.6% | 3.671% | 16.6% | 0.2747 | 0.9080 |
| extra_trees | 0.7232 | 80.1% | 4.803% | 13.1% | 0.2253 | 0.9044 |
| xgboost | 0.7465 | 83.0% | 5.308% | 12.4% | 0.2157 | 0.9035 |

[Model comparison](results/priority_search_v2/model_comparison.png) · [PR curves](results/priority_search_v2/precision_recall_curves.png) · [Metrics CSV](results/priority_search_v2/model_comparison.csv) · [Full results and protocol](results/priority_search_v2/report.json)

Model settings and thresholds were selected using chronological validation. Test periods have already been inspected, so comparisons are exploratory rather than a fresh holdout. A score supports review and does not establish fraud or authorize an account decision.

## Clustering

MiniBatch K-means selected **k=2**. Training silhouette: **0.128**; mean seed ARI: **0.550**.

Weak/unstable geometry: no candidate satisfied both quality floors; do not claim meaningful fraud groups.

Preprocessing and k selection use training inputs only. Fraud labels and label-derived features are excluded from the inputs and used only afterward to interpret cluster fraud rates. Clusters are not fraud predictions; silhouette is not classification accuracy.

[Interpretation](results/clustering_v1/README.md) · [Silhouette and stability](results/clustering_v1/silhouette_stability.png) · [Cluster sizes](results/clustering_v1/cluster_sizes.png) · [Feature profiles](results/clustering_v1/feature_profiles.png) · [Fraud-rate interpretation](results/clustering_v1/fraud_rates.png)

## Training

Place the original downloaded files in `projects/handbook/data/raw/`. Keep the raw files local and follow their source licences. From the repository root, prepare the data:

```bash
python -c "import sys; sys.path.insert(0, 'ml_core/training'); from priority_data import prepare; prepare('handbook')"
python ml_core/training/priority_search.py --dataset handbook
python ml_core/training/clustering.py --dataset handbook
```

Completed experiment folders are preserved and may report already complete or reuse cached fits. Use a separate working copy and a new versioned output directory for a new search; do not overwrite the published evidence. Run classification and clustering separately.

## Dataset and licence

- [Official simulated-data repository](https://github.com/Fraud-Detection-Handbook/simulated-data-raw)
- [Fraud Detection Handbook](https://github.com/Fraud-Detection-Handbook/fraud-detection-handbook)
- [Official simulation notebook](https://github.com/Fraud-Detection-Handbook/fraud-detection-handbook/blob/main/Chapter_3_GettingStarted/SimulatedDataset.ipynb)

The Handbook code repository uses GPL-3.0. This project does not copy its implementation; it has an original
pipeline for the published output data. The separate raw-data repository does not display an explicit data
licence file, so verify redistribution permission. Raw files are kept local and ignored by Git.


Raw datasets and row-level prediction exports are not redistributed here. Code and dataset licences are separate; check the original source terms before reuse.

[Selected-model identity and operating points](docs/FINAL_MODEL.md) · [Conda workflow](docs/CONDA_GUIDE.md)

## Prepared data and reproducibility

[CSV export, scoring, refitting and prediction commands](docs/CONDA_GUIDE.md). Each export has a data dictionary and checksum manifest. Refit outputs are separate from the selected checkpoint.
