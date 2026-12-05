# Elliptic Bitcoin AML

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
python projects/elliptic/app.py
```

Open http://127.0.0.1:8050/. This serves the elliptic project only; `python run_dashboards.py` serves all eight datasets. Saved models work without downloading the raw data. Use the example engineered record shown in the dashboard; raw transaction rows may require preprocessing.

In PyCharm, open the repository folder and select the `fraudsuite` conda environment as interpreter. Training uses Mac/Linux file locks; inference does not require them.

## Project structure

| Path (inside `projects/elliptic/`) | Contents |
|---|---|
| `app.py` | Dashboard and API for this dataset only (`python projects/elliptic/app.py`) |
| `models/fraudbench/` | Dataset-specific package: data loading, feature engineering and the original standalone pipeline |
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
| `scripts/elliptic/` (repository root) | Download and utility scripts: download_data.py, export_example.py |
| `tests/projects/elliptic/` (repository root) | Tests of this dataset's own package |

Shared code sits at the repository root: `ml_core/training/` (preprocessing, classification, clustering), `ml_core/app.py` and `ml_core/dashboard/` (API and dashboard), `ml_core/predict.py` (command-line scoring).

Small `__init__.py`, `.gitkeep` and launcher files support packaging or folder layout; the main implementation lives in the source and training modules.

## Classification results

Experiment: `feature_policy_v4`. Selected model: **xgboost**. The table uses the 5% calibration-FPR headline operating point; actual later-period FPR can differ. 1% is secondary.

| Model | PR-AUC | Recall | FPR | Precision | F1 | ROC-AUC |
|---|---:|---:|---:|---:|---:|---:|
| logistic_regression | 0.1579 | 54.7% | 12.629% | 17.3% | 0.2630 | 0.8207 |
| random_forest | 0.5449 | 50.2% | 6.712% | 26.6% | 0.3478 | 0.8555 |
| extra_trees | 0.5366 | 51.2% | 6.795% | 26.7% | 0.3513 | 0.8287 |
| xgboost | 0.5333 | 51.5% | 6.724% | 27.0% | 0.3544 | 0.8032 |

[Model comparison](results/feature_policy_v4/model_comparison.png) · [PR curves](results/feature_policy_v4/precision_recall_curves.png) · [Metrics CSV](results/feature_policy_v4/model_comparison.csv) · [Full results and protocol](results/feature_policy_v4/report.json)

Model settings and thresholds were selected using chronological validation. Test periods have already been inspected, so comparisons are exploratory rather than a fresh holdout. A score supports review and does not establish fraud or authorize an account decision.

[Model card](results/feature_policy_v4/MODEL_CARD.md) · [Threshold-policy comparison](results/feature_policy_v4/threshold_policies.csv)

The dashboard supports five calibration FPR budgets, optional review-capacity limits and an approximate one-sided 95% calibration FPR bound. These are calibration diagnostics, not guarantees of future FPR or alert volume.

The selected Elliptic classifier remains an offline benchmark using supplied neighbour aggregates. It is not validated for use at transaction creation. Incoming-only candidates are reported separately. This dataset concerns Bitcoin AML, not bank-account applications.

## Clustering

MiniBatch K-means selected **k=2**. Training silhouette: **0.628**; mean seed ARI: **0.925**.

Passed stated training size/repeatability floors; this does not establish fraud relevance.

Preprocessing and k selection use training inputs only. Fraud labels and label-derived features are excluded from the inputs and used only afterward to interpret cluster fraud rates. Clusters are not fraud predictions; silhouette is not classification accuracy.

[Interpretation](results/clustering_extended_v2/README.md) · [Silhouette and stability](results/clustering_extended_v2/silhouette_stability.png) · [Cluster sizes](results/clustering_extended_v2/cluster_sizes.png) · [Feature profiles](results/clustering_extended_v2/feature_profiles.png) · [Fraud-rate interpretation](results/clustering_extended_v2/fraud_rates.png)

## Training

Place the original downloaded files in `projects/elliptic/data/raw/`. Keep the raw files local and follow their source licences. From the repository root, prepare the data:

```bash
python -c "import sys; sys.path.insert(0, 'ml_core/training'); from priority_data import prepare; prepare('elliptic')"
python ml_core/training/feature_policy_search.py --dataset elliptic
python ml_core/training/clustering.py --dataset elliptic
```

Completed experiment folders are preserved and may report already complete or reuse cached fits. Use a separate working copy and a new versioned output directory for a new search; do not overwrite the published evidence. Run classification and clustering separately.

## Dataset and licence

- [Canonical Elliptic distribution](https://www.kaggle.com/datasets/ellipticco/elliptic-data-set)
- Real Bitcoin transaction graph labelled as licit, illicit or unknown
- 203,769 transaction nodes over 49 time steps
- Canonical licence: CC BY-NC-ND 4.0; verify terms before redistribution

This baseline trains only on labelled nodes and uses the 165 published node features. It does not use the edge list, so it is a tabular baseline rather than a graph neural network. Unknown labels are excluded rather than treated as legitimate.


Raw datasets and row-level prediction exports are not redistributed here. Code and dataset licences are separate; check the original source terms before reuse.

## Citation

Weber, M. et al., “Anti-Money Laundering in Bitcoin: Experimenting with Graph Convolutional Networks for Financial Forensics,” 2019.

[Selected-model identity and operating points](docs/FINAL_MODEL.md) · [Conda workflow](docs/CONDA_GUIDE.md)

## Prepared data and reproducibility

[CSV export, scoring, refitting and prediction commands](docs/CONDA_GUIDE.md). Each export has a data dictionary and checksum manifest. Refit outputs are separate from the selected checkpoint.
