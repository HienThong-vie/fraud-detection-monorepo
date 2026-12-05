# Fraud detection monorepo

Fraud-detection models for eight public datasets, a dashboard and API that score records with the frozen models, and
**FraudLM**, a GPT-2 XL model with a LoRA adapter that explains the classifiers' outputs to a fraud analyst. Built for
COS30049 Computing Technology Innovation Project (Swinburne University of Technology Vietnam), group COS30049.2-1.

The tools are decision support: they rank cases for a fraud analyst at a fixed false-positive budget. They never
approve, reject or block anyone, and a model score is not proof of fraud. Age, income and employment status are never
given as the reason for a result.

New here? Read [docs/TEACHER_GUIDE.md](docs/TEACHER_GUIDE.md) for a fifteen-minute route through the repository.

## Quick start

```bash
conda env create -f environment.yml      # Python 3.12 environment "fraudsuite" with the tested versions
conda activate fraudsuite
python run_dashboards.py                 # dashboard for all eight datasets: http://127.0.0.1:8050/
```

On Windows you can double-click `Start_Dashboard.cmd` instead. `python run_dashboards.py --dataset baf` serves one
dataset, and so does `python projects/baf/app.py`. The saved models are in the repository, so scoring needs no
downloads.

```bash
python ml_core/predict.py --dataset sparkov --input projects/sparkov/examples/sparkov.json      # prepared record
python ml_core/training/reproduce_from_prepared.py predict --record projects/baf/examples/baf_raw_record.json  # raw BAF application
python scripts/verify_manifests.py --group models    # committed models match their recorded checksums
python scripts/run_tests.py                          # every test group, one process each
```

## Repository layout

```text
fraud-detection-monorepo/
├── README.md                  this file
├── Start_Dashboard.cmd        Windows launcher for the dashboard
├── run_dashboards.py          starts the dashboard and API (ml_core/app.py)
├── pyproject.toml             project description and ML dependencies
├── environment.yml            conda environment "fraudsuite" (requirements.txt, requirements-lock.txt)
├── configs/
│   ├── datasets_registry.json     the eight datasets shown in the dashboard
│   ├── final_models.json          frozen champion of each dataset: checkpoint, checksum, thresholds, test metrics
│   ├── fraudllm/                  FraudLM prediction registry and training settings
│   └── device_profiles/           FraudLM device profiles: cpu.json, colab.json, rtx5060.json, device.json
├── projects/
│   └── <dataset>/             baf, ieee, paysim, sparkov, banksim, ulb, elliptic, handbook
│       ├── README.md              dataset, method, results and licence of this project
│       ├── app.py                 dashboard and API for this dataset only
│       ├── data/                  raw/ (downloads, not in Git), prepared/ (cache), final/ (final-model data manifest)
│       ├── models/                the project's own package, train.py, cluster.py, preprocess.py, evaluate.py,
│       │                          checkpoints/ (production model)
│       ├── results/               one folder per experiment: reports, charts, champion models; legacy/ = first pipeline
│       ├── configs/  docs/  examples/
│       └── analysis/              (BAF only) EDA and Isolation Forest notebooks
├── ml_core/                   code shared by the eight projects
│   ├── paths.py                   every folder location
│   ├── training/                  data preparation, supervised searches, clustering, exports
│   ├── app.py  dashboard/         API and web page
│   ├── predict.py                 command-line scoring
│   └── utils/                     model worker, verification scripts
├── fraudllm/                  FraudLM (own environment: fraudllm/environment.yml)
│   ├── chat.py                    run-2 chat over the eight classifiers (was chat_multisource.py)
│   ├── chat_run1.py               run-1 chat, BAF demo
│   ├── run_device.py              chat, train or compare with a device profile
│   ├── Run_FraudLLM_Colab.ipynb   the same on Google Colab
│   ├── core/                      GPT-2, LoRA, training, prompts, guards (was training_model/ and utils/)
│   ├── data/                      training data and grounding tables (was dataset/ and preprocessed/)
│   ├── checkpoints/               adapters and weights (not in Git)
│   └── preprocess_data/  evaluation/  kaggle/  docs/
├── scripts/
│   ├── import_inputs.py           puts downloaded datasets and private FraudLM inputs in place
│   ├── verify_manifests.py        checks files against recorded SHA-256 checksums
│   ├── run_tests.py               runs the test groups
│   └── <dataset>/                 download and export helpers
├── tests/                     ml/, projects/<dataset>/, analysis/, fraudllm/
└── docs/
    ├── TEACHER_GUIDE.md           where to look and what to run
    ├── ARCHITECTURE_AND_LOGS.md   how the parts fit together; FraudLM plan, grounding and team log
    ├── DISTRIBUTION.md            data sources, licences, what may be shared
    ├── MIGRATION_MAP.md           where every file of the source repositories went
    ├── AI_DECLARATION.md          the single declaration of AI use
    └── submissions/               the A2 submission and reviews/
```

### Layout notes

The layout follows the structure our teacher suggested, with these differences:

- **`ml_core/`** holds the code that all eight projects share (the supervised searches, clustering, the dashboard and
  the model worker). Copying it into each project would mean eight copies to keep in step. Each project's `models/`
  keeps its own package, the launchers `train.py` and `cluster.py`, and its production model in `checkpoints/`.
- **`projects/<dataset>/results/`** keeps each experiment's outputs together: reports, charts and the champion model
  that `configs/final_models.json` names by path and checksum.
- **`configs/`, `docs/` and `examples/`** of each project stay inside the project, next to the code that reads them.
- **FraudLM** keeps `chat_run1.py` (the evaluated run-1 demo) next to `chat.py`, a fourth device profile
  `rtx5060.json` (the team's training PC), and `kaggle/` (runbooks and scripts of the Kaggle runs).
- **`tests/`** is split by group. Each group runs in its own process (`scripts/run_tests.py`), because Sparkov,
  BankSim, ULB and Elliptic each ship a different package with the same name, `fraudbench`.
- PyCharm run configurations (`.run/`) were not carried over; the commands are in the READMEs.

## Datasets and results

| Dataset | Folder | Champion | Experiment | Test PR-AUC | Recall | Precision | FPR | Threshold |
|---|---|---|---|---:|---:|---:|---:|---:|
| BAF Base (bank account opening) | `projects/baf/` | CatBoost | `feature_policy_v4` | 0.213 | 51.1% (359/702) | 16.9% | 3.58% | 0.3008 |
| IEEE-CIS (card-not-present) | `projects/ieee/` | XGBoost | `feature_policy_v4` | 0.524 | 65.4% (911/1,392) | 28.8% | 5.83% | 0.2634 |
| PaySim (mobile money) | `projects/paysim/` | Random forest | `feature_policy_v4` | 0.526 | 83.6% (559/669) | 10.2% | 9.99% | 0.0041 |
| Sparkov (credit card) | `projects/sparkov/` | CatBoost | `fit_balance_v3` | 0.886 | 97.9% (189/193) | 7.1% | 4.94% | 0.0229 |
| BankSim (bank payments) | `projects/banksim/` | CatBoost | `priority_search_v2` | 0.803 | 94.3% (509/540) | 16.5% | 5.21% | 0.0099 |
| ULB credit card | `projects/ulb/` | XGBoost | `fit_balance_v3` | 0.764 | 89.4% (59/66) | 2.8% | 4.13% | 0.3989 |
| Elliptic (Bitcoin), offline benchmark | `projects/elliptic/` | XGBoost | `feature_policy_v4` | 0.533 | 51.5% (210/408) | 27.0% | 6.72% | 0.1010 |
| Fraud Detection Handbook (card) | `projects/handbook/` | Random forest | `priority_search_v2` | 0.770 | 80.6% (361/448) | 16.6% | 3.67% | 0.2372 |

Recall, precision and FPR are measured on each dataset's test sample at a threshold calibrated to a 5% FPR budget on
earlier data; FPR is the observed test value, so it can land above or below 5%. All numbers come from
`configs/final_models.json`, which also holds the 1% operating point. Each dataset has its own test period and
sample, so rows are not directly comparable. The test partitions were looked at across experiments v1–v4, so these
are exploratory comparisons, not an untouched holdout. BAF Base is the main dataset; the other seven test the same
method on other kinds of fraud. The Elliptic model uses supplied neighbour aggregates and is not validated for use at
transaction time.

Every project compares four model families (logistic regression, random forest, extra trees and a gradient-boosted
model: CatBoost or XGBoost) and runs a separate, exploratory K-means clustering. Details, fairness checks and
limitations are in each `projects/<dataset>/README.md` and `docs/FINAL_MODEL.md`.

## Retraining

Raw data is not in Git. Download it (sources and licences in [docs/DISTRIBUTION.md](docs/DISTRIBUTION.md)), then:

```bash
python scripts/import_inputs.py --from <download folder>    # copies each file to projects/<dataset>/data/raw/
python scripts/verify_manifests.py --group raw              # checks the files that have a recorded checksum
python projects/<dataset>/models/train.py                   # runs the dataset's selected experiment
python projects/<dataset>/models/cluster.py                 # clustering
```

New outputs go to `projects/<dataset>/results/`. The frozen champions stay the reference; retrained models can differ
slightly with other library versions or operating systems. Each project's `docs/CONDA_GUIDE.md` lists the other
commands (the original pipeline, prepared-data exports, reproduction from the final CSV).

## FraudLM

FraudLM answers a fraud analyst's questions about one scored case. It reads the classifier's model score, threshold
and observed input values from the prediction registry at run time, and rule-based guards refuse decision requests
and protected attributes. Run 1 (`xl_r16_v1`, BAF) is the evaluated adapter; run 2 (`xl_r16_multidata_5060_v1`)
continued training on the outputs of the eight classifiers. Adapters and generated data are private and not in Git.
Setup, device profiles, commands and evaluation: [fraudllm/README.md](fraudllm/README.md).

```bash
conda env create -f fraudllm/environment.yml && conda activate fraudlm2
cd fraudllm
python run_device.py check                 # active device profile (configs/device_profiles/device.json)
```

## Tests

```bash
python scripts/run_tests.py                                     # ML groups: ml, projects/<dataset>, analysis
python scripts/run_tests.py fraudllm --fraudllm-python <path>   # FraudLM tests with the fraudlm2 Python
python scripts/run_tests.py --list
```

Known failures that come from the original repositories (XGBoost models on Windows, two legacy BAF tests under
pandas 3, `nbformat` missing for the notebook test) are listed in the
[teacher guide](docs/TEACHER_GUIDE.md#4-known-issues).

## Data, licences and sharing

The datasets keep their own licences, which are separate from the code. Raw data, row-level predictions, final-model
CSV exports and FraudLM weights are not committed. See [docs/DISTRIBUTION.md](docs/DISTRIBUTION.md) before sharing any
data or model.

## Sources and credits

- Datasets: BAF (Jesus et al. 2022), IEEE-CIS Fraud Detection, PaySim, Sparkov, BankSim, ULB credit-card fraud,
  Elliptic, and the Fraud Detection Handbook simulated data; links and citations in each project README.
- FraudLM builds on Sebastian Raschka's *Build a Large Language Model (From Scratch)* and its companion repository,
  and uses OpenAI's GPT-2 weights.
- The code comes from the team's repositories `fraud-detection-datasets` (eight branches) and `fraudlm-v2-5060`;
  [docs/MIGRATION_MAP.md](docs/MIGRATION_MAP.md) lists every file's origin and commit.
- Declaration of AI use: [docs/AI_DECLARATION.md](docs/AI_DECLARATION.md).
