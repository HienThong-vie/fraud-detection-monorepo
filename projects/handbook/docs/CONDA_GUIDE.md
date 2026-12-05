# Environment and prepared-data workflow

Run from the repository root, in PyCharm Terminal or a shell:

```bash
conda env create -f environment.yml
conda activate fraudsuite
python -m pytest tests/ml -q
python projects/handbook/app.py
```

In a second terminal with the same environment:

```bash
python ml_core/training/prepared_workflow.py export handbook
python ml_core/training/prepared_workflow.py score handbook
python ml_core/training/prepared_workflow.py refit handbook
python ml_core/training/prepared_workflow.py predict handbook --record projects/handbook/results/priority_search_v2/example.json
```

The prepared export is `projects/handbook/data/final/model_data.csv`. The adjacent dictionary identifies model inputs; the manifest records full-precision values, dtypes, splits, size and checksum.

Export requires the original locally installed dataset or prepared cache. Once exported, score and refit read the CSV and adjacent metadata only; keep those files together. CSV files and row-level predictions are not redistributed in Git. Request them from the dataset owner and verify the manifest checksum. Never unpickle an untrusted checkpoint.

Refit uses the selected hyperparameters and train rows only, with thresholds calibrated on the calibration period. It writes a separate checkpoint under `projects/handbook/models/checkpoints/prepared_refit/` and does not replace the frozen champion. Existing exports/refits are preserved; use a new output directory to repeat them. Generic prediction expects prepared features, not arbitrary raw transactions.

The API/dashboard default to this dataset's selected model and the 5% calibration-FPR budget; 1% remains secondary. Actual later FPR can differ. Test periods have been inspected previously and are not a fresh holdout.

Python/model-library versions are pinned. Conda installs Python and pip; pip installs the locked libraries. Mac/Linux training uses file locks. Four supervised model families and clustering remain comparison evidence.
