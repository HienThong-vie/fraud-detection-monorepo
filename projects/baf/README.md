# Bank Account Fraud Detection

A Python project for fraud-data analysis, supervised classification and exploratory clustering. It includes trained pipelines, a local dashboard, evaluation charts and reproducible training code.

## Features

- Four supervised classifiers: logistic regression, random forest, extra trees, catboost.
- Separate MiniBatch K-means segmentation with training-only selection and seed-stability checks.
- Time-ordered data splits, validation-calibrated alert thresholds and saved model pipelines.
- FastAPI dashboard for predictions, metrics and downloadable evaluation files.

## Quick start

Run from the repository root; setup is described in the [main README](../../README.md).

```bash
conda env create -f environment.yml
conda activate fraudsuite
python projects/baf/app.py
```

Open http://127.0.0.1:8050/. This serves the baf project only; `python run_dashboards.py` serves all eight datasets. Saved models work without downloading the raw data. Use the example engineered record shown in the dashboard; raw transaction rows may require preprocessing.

In PyCharm, open the repository folder and select the `fraudsuite` conda environment as interpreter. Training uses Mac/Linux file locks; inference does not require them.

## Project structure

| Path (inside `projects/baf/`) | Contents |
|---|---|
| `app.py` | Dashboard and API for this dataset only (`python projects/baf/app.py`) |
| `models/ai4cyber/` | Dataset-specific package: data loading, feature engineering and the original standalone pipeline |
| `models/train.py`, `models/cluster.py` | Launchers for the shared classification and clustering code in `ml_core/training/` |
| `models/preprocess.py`, `models/evaluate.py` | Original standalone preprocessing and metric commands |
| `models/checkpoints/` | Frozen production checkpoint (`production_model.joblib`) and its model card; `legacy_7919ca0/` keeps the previous production model |
| `configs/` | Training configuration |
| `data/raw/` | Original downloaded files; excluded from Git |
| `data/prepared/` | Prepared tables written by the pipeline; excluded from Git |
| `data/final/` | Final-model data dictionary and checksum manifest; the exported CSV is excluded from Git |
| `results/` | Experiment outputs: saved pipelines, metrics, charts and model cards |
| `results/legacy/` | Outputs of the original standalone repository (earlier baselines, including BAF Variants I–V) |
| `examples/` | Example records for the dashboard and API |
| `docs/` | Selected model, model cards, conda workflow and provenance |
| `analysis/` | BAF exploration (`eda_A2-09.ipynb`) and historical Isolation Forest vs logistic-regression diagnostics (`isolation_forest_A2-13.ipynb`), with stored outputs; see `analysis/README.md`; they need the original `Base.csv` in `data/raw/` |
| `scripts/baf/` (repository root) | Download and utility scripts: download_baf.py, make_demo_data.py, build_training_log.py, export_base_for_zip.py |
| `tests/projects/baf/` (repository root) | Tests of this dataset's own package |

Shared code sits at the repository root: `ml_core/training/` (preprocessing, classification, clustering), `ml_core/app.py` and `ml_core/dashboard/` (API and dashboard), `ml_core/predict.py` (command-line scoring).

Small `__init__.py`, `.gitkeep` and launcher files support packaging or folder layout; the main implementation lives in the source and training modules.

## Classification results

Experiment: `feature_policy_v4`. Selected model: **catboost**. The table uses the 5% calibration-FPR headline operating point; actual later-period FPR can differ. 1% is secondary.

| Model | PR-AUC | Recall | FPR | Precision | F1 | ROC-AUC |
|---|---:|---:|---:|---:|---:|---:|
| logistic_regression | 0.1746 | 44.7% | 3.160% | 16.8% | 0.2440 | 0.8952 |
| random_forest | 0.1534 | 38.3% | 2.976% | 15.5% | 0.2207 | 0.8816 |
| extra_trees | 0.1525 | 36.3% | 2.889% | 15.2% | 0.2142 | 0.8744 |
| catboost | 0.2127 | 51.1% | 3.584% | 16.9% | 0.2539 | 0.9066 |

[Model comparison](results/feature_policy_v4/model_comparison.png) · [PR curves](results/feature_policy_v4/precision_recall_curves.png) · [Metrics CSV](results/feature_policy_v4/model_comparison.csv) · [Full results and protocol](results/feature_policy_v4/report.json)

Model settings and thresholds were selected using chronological validation. Test periods have already been inspected, so comparisons are exploratory rather than a fresh holdout. A score supports review and does not establish fraud or authorize an account decision.

[Model card](results/feature_policy_v4/MODEL_CARD.md) · [Threshold-policy comparison](results/feature_policy_v4/threshold_policies.csv)

The dashboard supports five calibration FPR budgets, optional review-capacity limits and an approximate one-sided 95% calibration FPR bound. These are calibration diagnostics, not guarantees of future FPR or alert volume.

## Clustering

MiniBatch K-means selected **k=5**. Training silhouette: **0.067**; mean seed ARI: **0.347**.

Weak or unstable geometry; no candidate met both size and repeatability floors.

Preprocessing and k selection use training inputs only. Fraud labels and label-derived features are excluded from the inputs and used only afterward to interpret cluster fraud rates. Clusters are not fraud predictions; silhouette is not classification accuracy.

[Interpretation](results/clustering_extended_v2/README.md) · [Silhouette and stability](results/clustering_extended_v2/silhouette_stability.png) · [Cluster sizes](results/clustering_extended_v2/cluster_sizes.png) · [Feature profiles](results/clustering_extended_v2/feature_profiles.png) · [Fraud-rate interpretation](results/clustering_extended_v2/fraud_rates.png)

## Training

Place the original downloaded files in `projects/baf/data/raw/`. Keep the raw files local and follow their source licences. From the repository root, prepare the data:

```bash
python -c "import sys; sys.path.insert(0, 'ml_core/training'); from priority_data import prepare; prepare('baf')"
python ml_core/training/feature_policy_search.py --dataset baf
python ml_core/training/clustering.py --dataset baf
```

Completed experiment folders are preserved and may report already complete or reuse cached fits. Use a separate working copy and a new versioned output directory for a new search; do not overwrite the published evidence. Run classification and clustering separately.

## Dataset and licence

- [Bank Account Fraud Dataset Suite (NeurIPS 2022) on Kaggle](https://www.kaggle.com/datasets/sgpjesus/bank-account-fraud-dataset-neurips-2022)
- [Official BAF documentation, datasheet, and citation](https://github.com/feedzai/bank-account-fraud)

The BAF data is provided under CC BY-NC-SA 4.0. Keep the source, licence, and citation with any analysis
or derived dataset, and do not commit the large raw CSV files to this repository.


Raw datasets and row-level prediction exports are not redistributed here. Code and dataset licences are separate; check the original source terms before reuse.

[Selected-model identity and operating points](docs/FINAL_MODEL.md) · [Conda workflow](docs/CONDA_GUIDE.md)

## Prepared data and reproducibility

[CSV export, scoring, refitting and prediction commands](docs/CONDA_GUIDE.md). Each export has a data dictionary and checksum manifest. Refit outputs are separate from the selected checkpoint.
