# Declaration of AI use

This file is the single record of generative-AI use in this repository; individual files do not repeat it. Dates
are DD/MM/YYYY. The team member who owns each part answers for it.

## Summary

| Part | Where it is now | Tool | What the tool did | Source of this record |
|---|---|---|---|---|
| ML suite: classifiers, clustering, dashboard, verification | `ml_core/`, `projects/<dataset>/models/` | OpenAI Codex | helped write parts of the code | Kha's answer to the team, 07/11/2026 |
| BAF final-data export, prepared-data workflow, independent check | `ml_core/training/export_final_model_data.py`, `ml_core/training/reproduce_from_prepared.py`, `ml_core/utils/independent_check_v4.py` | Claude Code (Anthropic) | drafted the first versions, 08/11/2026 | the team's submission-fix records |
| BAF Isolation Forest analysis (task A2-13) | `projects/baf/analysis/a2_analysis/isoforest.py`, `projects/baf/analysis/isolation_forest_A2-13.ipynb` | Claude (Anthropic) | drafted the module and the notebook | the files' original headers |
| FraudLM run 1: code, tests, plan, reviews, evaluation notes | `fraudllm/`, `tests/fraudllm/`, `docs/ARCHITECTURE_AND_LOGS.md` (FraudLM sections), `docs/submissions/reviews/` | Claude Code (Anthropic) | built FraudLM under Thông's direction | the files' original headers and the FraudLM team log |
| FraudLM training data | rows with source `synthetic:generated-qa-v1` in `fraudllm/data/` | Claude (Anthropic) | wrote question paraphrases and concept answers | `fraudllm/data/DATA_CARD_notes.md`, `fraudllm/data/source_tag_migration.json` |
| Restructure into this repository, 05/12/2026 | the whole repository | Claude Code (Anthropic) | moved the files, updated paths, wrote the new files | this restructure |
| A2 report | `docs/submissions/HCMC_COS30049.2-Group1-A2_Report-2.pdf` | Claude Code (Anthropic) | drafted the text and built the Word file | Thông's decision, 07/11/2026 |

## 1. ML suite

Kha, the team's data and ML lead, told the team on 07/11/2026 that OpenAI Codex helped write the ML suite
(`experiment_suite/` in the repository `fraud-detection-datasets`). In this repository that code is `ml_core/` and
the projects' `models/` folders. Which files, and how much of each, was not recorded.

On 08/11/2026 Claude Code drafted fixes for Khải's code review (K1–K5): the BAF final-data export
(`export_final_model_data.py`), the prepared-data workflow (`reproduce_from_prepared.py`), the conda environment
file, default settings for the v4 model, docstrings in 13 files, and the independent check
(`independent_check_v4.py`, result in `projects/baf/results/independent_check_v4_result.json`). They were handed
over as a patch, and commit `1ac3f13` of `fraud-detection-datasets` added files with these names. How much of the
patch that commit kept was not recorded.

## 2. BAF Isolation Forest analysis (task A2-13)

`projects/baf/analysis/a2_analysis/isoforest.py` and `projects/baf/analysis/isolation_forest_A2-13.ipynb` were
drafted with Claude (Anthropic) for Thông, who owns them. The figure pass of 05/11/2026, which changed only the three
plotting functions for figures 12–14, was also made with Claude. The files' headers said so until commit `2de0eed` of
`fraud-detection-datasets` removed those lines; this declaration replaces them.

## 3. FraudLM

**Run 1 (`xl_r16_v1`, 06/11/2026).** FraudLM was built with Claude Code under Thông's direction. Claude Code worked
in the roles named in the FraudLM team log (lead, model-builder, data-builder, chat-builder, trainer, evaluator and
reviewer); Thông approved the GPT-2 XL + LoRA route and each gate. This covers:

- the code and tests. The 46 files below carried the line "Written with help from Claude Code (Anthropic); reviewed
  by Thong." until commit `cbebe57` of `fraudlm-v2-5060` removed it. Some of them were changed later for run 2 and
  for this restructure;
- the other files of that build that have no header, such as configuration and guides;
- the build plan, the grounding notes and the team log, now in `docs/ARCHITECTURE_AND_LOGS.md`;
- the gate reviews in `docs/submissions/reviews/`, written in the reviewer role;
- the evaluation notes, `fraudllm/evaluation/EVAL_NOTES.md`.

| Folder | Files |
|---|---|
| `fraudllm/` | `chat_run1.py` |
| `fraudllm/core/` | `chat_facts.py`, `generate.py`, `gpt_model.py`, `guard.py`, `load_gpt2_weights.py`, `lora.py`, `prompt.py`, `sft_data.py`, `train_sft.py` |
| `fraudllm/evaluation/` | `__init__.py`, `baselines.py`, `make_figures.py`, `metrics.py`, `pick_examples.py`, `run_eval.py` |
| `fraudllm/kaggle/` | `eval_bundle.py`, `eval_job.py`, `feasibility.py`, `feasibility_bundle.py`, `make_bundle.py`, `train_bundle.py` |
| `fraudllm/preprocess_data/` | `build_ml_scores.py`, `build_sft.py`, `common.py`, `concepts.py`, `facts.py`, `fetch_public.py`, `public_sets.py`, `templates_explain.py`, `templates_policy.py`, `text_utils.py` |
| `tests/fraudllm/` | `test_chat.py`, `test_chat_facts.py`, `test_dataset.py`, `test_eval_job.py`, `test_eval_metrics.py`, `test_generate.py`, `test_gpt_model.py`, `test_guard.py`, `test_load_weights.py`, `test_lora.py`, `test_prompt.py`, `test_sft_data.py`, `test_train_sft.py`, `test_train_smoke.py` |

**Run 2 (`xl_r16_multidata_5060_v1`, 07–08/11/2026).** Kha's changes in `fraudlm-v2-5060` (the multisource chat, the
prediction registry and the RTX 5060 training) record no AI tool; see section 7.

**Training data.** Rows whose `source` is `synthetic:generated-qa-v1` were written with Claude (Anthropic): question
wording paraphrased from hand-written questions, and the concept answers in `fraudllm/preprocess_data/concepts.py`.
The other answers come from templates, with numbers copied from the case context or the fact tables. The label was
`llm:claude-sonnet` until commit `e37fc1c` of `fraudlm-v2-5060` renamed it; no row's content changed
(`fraudllm/data/source_tag_migration.json`).

| File | Rows | Rows written with Claude |
|---|---:|---:|
| `fraudlm_sft_train.json` | 12,000 | 7,235 |
| `fraudlm_sft_val.json` | 500 | 308 |
| `fraudlm_sft_test.json` | 500 | 365 |
| `fraudlm_demo_months67.json` | 300 | 270 |

## 4. This repository (05/12/2026)

Thông asked for the restructure, and the layout follows the structure the team's teacher suggested. All of it was
done with Claude Code:

- the script that moved the files and wrote `docs/MIGRATION_MAP.md` and the merged registries in `configs/` (the
  first commit);
- changes to 209 existing files, mostly paths, plus the rebuilt Kaggle bundles;
- the new files: `README.md`, `Start_Dashboard.cmd`, `run_dashboards.py`, `pyproject.toml`, `.gitignore`,
  `scripts/import_inputs.py`, `scripts/verify_manifests.py`, `scripts/run_tests.py`, `ml_core/paths.py`,
  `projects/<dataset>/app.py` (8 files), `fraudllm/core/device_profile.py`, `fraudllm/Run_FraudLLM_Colab.ipynb`,
  `configs/device_profiles/colab.json`, `configs/device_profiles/device.json`, `configs/fraudllm/train_colab_t4.json`,
  `tests/fraudllm/conftest.py`, `tests/projects/<dataset>/conftest.py` (8 files), `docs/TEACHER_GUIDE.md`,
  `docs/submissions/README.md` and this declaration;
- the Architecture section of `docs/ARCHITECTURE_AND_LOGS.md` and the section "Datasets of the eight ML projects"
  in `docs/DISTRIBUTION.md`.

## 5. A2 report

`docs/submissions/HCMC_COS30049.2-Group1-A2_Report-2.pdf`: Thông decided on 07/11/2026 that Claude Code would write
the report text. Claude Code drafted it from the team's code outputs and notes and built the Word file (drafts v3 to
v4.1, 07–08/11/2026). The team produced the final Word file and this PDF on 08/11/2026.

## 6. AI models that are part of the work

These are components of the project, not help with writing it.

- FraudLM is GPT-2 XL with a LoRA adapter. The base weights are OpenAI's GPT-2 release, and the model code follows
  Raschka (2024), *Build a Large Language Model (From Scratch)*.
- Part of FraudLM's public training data, `yahma/alpaca-cleaned` (1,200 training rows), is a cleaned copy of
  Stanford Alpaca, whose answers were generated with OpenAI's text-davinci-003.
- The classifiers and the clustering are the team's own models, trained on the eight datasets.

## 7. Not recorded

- Which ML-suite files OpenAI Codex helped with (Kha).
- Whether an AI tool helped with the FraudLM run-2 changes (Kha).
- The BAF EDA (`projects/baf/analysis/a2_analysis/eda.py`, `eda_A2-09.ipynb`) and the profiling notebook
  (`baf_profiling.ipynb`): their files hold no record either way.
