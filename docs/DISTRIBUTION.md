# Data and model distribution

The original FraudLM code repository (`fraudlm-v2-5060`) is public; who can see this combined repository is a team decision. The `xl_r16_multidata_5060_v1` model Release was changed to a recoverable draft on 8 November 2026; its adapter archive and checksum asset were retained. Drafting does not revoke previously downloaded copies or constitute licence clearance.

Do not republish model assets or generated prediction/SFT data until applicable terms and permissions have been reviewed. There is no blanket redistribution clearance for the mixed-source adapter. This is an unresolved permission check, not a conclusion that a particular data licence necessarily applies to model weights.

## Source inventory

| Source | Canonical reference | Review status |
|---|---|---|
| BAF | https://www.kaggle.com/datasets/sgpjesus/bank-account-fraud-dataset-neurips-2022 | Recorded dataset terms CC BY-NC-SA 4.0; repository code licence is separate |
| IEEE-CIS | https://www.kaggle.com/competitions/ieee-fraud-detection | Competition data terms require checking; redistribution not cleared |
| PaySim | https://www.kaggle.com/datasets/ealaxi/paysim1 | Verify source/version-specific terms |
| Handbook | https://github.com/Fraud-Detection-Handbook/simulated-data-raw | No explicit root licence in checked upstream listing; permission unresolved |
| Sparkov | https://www.kaggle.com/datasets/kartik2112/fraud-detection | Local records distributor CC0; verify supplied version |
| BankSim | https://www.kaggle.com/datasets/ealaxi/banksim1 | Verify source/version-specific terms |
| ULB | https://www.kaggle.com/datasets/mlg-ulb/creditcardfraud | Verify distributor terms and attribution |
| Elliptic | https://www.elliptic.co/forensics | Local records CC BY-NC-ND 4.0; derivative/model redistribution not cleared |

Original instruction sources are documented in `fraudllm/data/SOURCES.md`. A redistribution review must cover those sources and pretrained weights too. Source-row metadata and required third-party attribution must be retained.

## Datasets of the eight ML projects

This section collects what each project's README records; it is not a licence review.

Raw files are never committed. Put them in `projects/<dataset>/data/raw/` with the project's download script, or with `python scripts/import_inputs.py --from <download folder>`; `python scripts/import_inputs.py --list` prints the expected file names and `python scripts/verify_manifests.py --group raw` checks the files that have a recorded checksum.

| Project | Raw files in `data/raw/` | Download helper | Licence or terms as recorded |
|---|---|---|---|
| `baf` | `Base.csv`, `Variant I.csv` ... `Variant V.csv` | `scripts/baf/download_baf.py` (Kaggle) | CC BY-NC-SA 4.0 (project README; Kaggle version 2) |
| `ieee` | `train_transaction.csv`, `train_identity.csv`, `test_transaction.csv`, `test_identity.csv`, `sample_submission.csv` | `scripts/ieee/link_data.py` (links an existing download) | Kaggle competition rules; download needs a Kaggle account that accepted them |
| `paysim` | `PS_20174392719_1491204439457_log.csv` | `scripts/paysim/download_paysim.py` | CC BY-SA 4.0 (project README); the FraudLM inventory above still lists it as "verify" |
| `sparkov` | `fraudTrain.csv`, `fraudTest.csv` | none; download from Kaggle | Distributor licence CC0 1.0 (project README) |
| `banksim` | `bs140513_032310.csv` | `scripts/banksim/download_data.py` | Not stated in the project README; team record of 07/11/2026: CC BY-NC-SA 4.0 |
| `ulb` | `creditcard.csv` | `scripts/ulb/download_data.py` | Not stated in the project README; team record of 07/11/2026: ODbL and DbCL |
| `elliptic` | `elliptic_txs_features.csv`, `elliptic_txs_classes.csv`, `elliptic_txs_edgelist.csv` | `scripts/elliptic/download_data.py` | CC BY-NC-ND 4.0 (project README); "verify terms before redistribution" |
| `handbook` | one `YYYY-MM-DD.pkl` per simulated day (183 files) | `scripts/handbook/download_handbook.py` | No explicit data licence in the raw-data repository (project README); the Handbook code is GPL-3.0 and is not copied |

The two records differ for PaySim, BankSim and ULB; the team should settle them before this repository is published.

### What the repository holds

- Code, configurations, documentation and tests.
- Aggregate results in `projects/<dataset>/results/` (metrics, charts, reports). Row-level prediction files are ignored, except the legacy `test_predictions.csv` files that the original repositories already published (`projects/*/results/legacy/`).
- The trained models: each project's champions in `results/<experiment>/` and its production model in `models/checkpoints/`. These are derived from the datasets above. Whether models trained on the IEEE-CIS competition data, the Elliptic data (NoDerivatives licence) and the Handbook data (no stated licence) may be published has not been checked.
- Final-model CSV exports (`projects/<dataset>/data/final/*.csv`) and prepared caches (`data/prepared/`) are generated locally and ignored; only their manifests and data dictionaries are committed.
- FraudLM: no adapter weights, pretrained weights or private generated data (see `fraudllm/.gitignore`); only the run-1 `run_config.json`.
