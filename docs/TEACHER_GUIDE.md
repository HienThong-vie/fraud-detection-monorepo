# Teacher guide

A short route through the repository for a marker or a new reader. The full description is in the
[root README](../README.md); how the parts connect is in [ARCHITECTURE_AND_LOGS.md](ARCHITECTURE_AND_LOGS.md).

## 1. Fifteen-minute check

Run everything from the repository root.

1. **Environment.** `conda env create -f environment.yml`, then `conda activate fraudsuite`.
2. **Frozen models.** `python scripts/verify_manifests.py --group models` checks every committed champion against
   the checksum in `configs/final_models.json` and that the data manifests and the FraudLM registry name the same
   models. It needs no downloads.
3. **Dashboard.** `python run_dashboards.py` (or double-click `Start_Dashboard.cmd` on Windows) opens
   http://127.0.0.1:8050/. Choose a dataset, score the example record, and compare experiments. The API
   documentation is at http://127.0.0.1:8050/docs.
4. **Command-line scoring.**
   `python ml_core/predict.py --dataset sparkov --input projects/sparkov/examples/sparkov.json` scores a prepared
   record; `python ml_core/training/reproduce_from_prepared.py predict --record projects/baf/examples/baf_raw_record.json`
   scores a raw BAF application with the final BAF model.
5. **Tests.** `python scripts/run_tests.py` runs each test group in its own process and prints one line per group.
   FraudLM tests need its own environment: `python scripts/run_tests.py fraudllm --fraudllm-python <fraudlm2 python>`.

Saved models are enough for steps 2–5. Retraining needs the raw data (section 3).

## 2. Where to find each part

| Topic | Where |
|---|---|
| Problem, datasets, results | [README](../README.md); each `projects/<dataset>/README.md` |
| Data collection and provenance | `projects/<dataset>/README.md` (section "Dataset and licence"), `projects/baf/docs/DATASET_PROVENANCE.md`, [DISTRIBUTION.md](DISTRIBUTION.md), the download helpers in `scripts/<dataset>/` |
| Data cleaning, missing values, encoding, scaling | `ml_core/training/upgrade_data.py` and `priority_data.py` (shared preparation); imputation, encoding and scaling inside the model pipelines of `ml_core/training/supervised_search.py` and `feature_policy_search.py`; each dataset's own package in `projects/<dataset>/models/<package>/` (`data.py`, `training.py`); `projects/baf/docs/LEAKAGE_CHECKLIST.md` |
| Data analysis | `projects/baf/analysis/` (EDA notebook, Isolation Forest notebook, helpers and saved outputs) |
| Model training and selection | `ml_core/training/` (`supervised_search.py`, `priority_search.py`, `fit_balance_search.py`, `feature_policy_search.py`; guides `FOUR_SUPERVISED.md`, `PRIORITY_SEARCH.md`) and `projects/<dataset>/models/train.py` |
| Evaluation (accuracy, precision, recall, F1, PR-AUC, ROC-AUC) | `projects/<dataset>/results/<experiment>/report.json` and `model_comparison.csv`; the frozen operating points in `configs/final_models.json`; `projects/<dataset>/docs/FINAL_MODEL.md` |
| Clustering | `ml_core/training/clustering.py`, `projects/<dataset>/models/cluster.py`, results in `projects/<dataset>/results/clustering_v1/` |
| Data used by the final models | `projects/<dataset>/data/final/` holds the manifest and data dictionary. The CSV itself is generated: `python ml_core/training/prepared_workflow.py export <dataset>` (BAF: `python ml_core/training/export_final_model_data.py`), which needs the raw data |
| Fairness check (BAF, age) | `projects/baf/results/final_evidence/fairness_age.json` |
| Additional ML: FraudLM | [fraudllm/README.md](../fraudllm/README.md); evaluation in `fraudllm/evaluation/` |
| Build history and reviews | [ARCHITECTURE_AND_LOGS.md](ARCHITECTURE_AND_LOGS.md) (FraudLM plan, grounding, team log), `docs/submissions/reviews/` |
| The A2 submission | `docs/submissions/` |
| Where each file came from | [MIGRATION_MAP.md](MIGRATION_MAP.md) |
| Declaration of AI use | [AI_DECLARATION.md](AI_DECLARATION.md) |

## 3. Retraining

1. Download the raw files (sources and licences in [DISTRIBUTION.md](DISTRIBUTION.md)) and run
   `python scripts/import_inputs.py --from <download folder>`; it puts each file in `projects/<dataset>/data/raw/`.
   `python scripts/verify_manifests.py --group raw` checks the files that have a recorded checksum.
2. `python projects/<dataset>/models/train.py` runs that dataset's selected experiment and writes a new folder in
   `projects/<dataset>/results/`. `python projects/<dataset>/models/cluster.py` runs the clustering.
3. The frozen champion stays the reference: a retrained model can differ slightly with other library versions or
   another operating system.

## 4. Known issues

These were present in the original repositories before the restructure; the restructure did not change them.

- On the Windows computer used for the restructure, the three XGBoost champions (IEEE-CIS, ULB, Elliptic) do not
  load (`XGBoostError: input stream corrupted`), so `tests/ml` reports three failures and the dashboard cannot
  score those datasets there. Their checksums match the record; the models were trained on a Mac.
- Two legacy BAF tests (`tests/projects/baf/test_data_controls.py`, `test_end_to_end.py`) fail with pandas 3
  ("Cannot use median strategy with non-numeric data").
- `tests/analysis` needs `nbformat`, which is not in `environment.yml`.
- Final-model CSV exports written on Windows or with another pandas version differ byte for byte from the
  recorded checksums (line endings, number formatting); the prepared-workflow scripts compare the data instead.
- The Colab notebook `fraudllm/Run_FraudLLM_Colab.ipynb` has not yet been run on Colab.

## 5. How this repository was made

The eight dataset branches of `fraud-detection-datasets` and the FraudLM repository `fraudlm-v2-5060` were
combined into the folder structure suggested by the teacher. Files were first moved unchanged, then paths were
updated; models, metrics and checksums are unchanged. Before and after the move, the API gave the same answers to
378 requests over the eight datasets, and the test results are the same as before apart from two tests that
checked the old folder layout and were removed. Where the layout differs from the suggestion, the README explains
why ("Layout notes").
