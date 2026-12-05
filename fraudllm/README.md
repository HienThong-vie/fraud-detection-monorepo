# FraudLM v2

GPT-2 XL with rank-16 LoRA for explaining fraud-classifier outputs. The model supports analyst review; it does not predict transactions independently, make customer decisions or prove fraud.

FraudLM is one part of this repository; the eight ML projects are in `../projects/` and the shared ML code in `../ml_core/`. FraudLM has its own environment because it needs PyTorch.

## Conda setup (CPU)

Use this optional CPU environment to read the code, run tests and chat without a GPU. For practical GPT-2 XL fine-tuning on the RTX 5060, follow [the device setup](docs/DEVICE_GUIDE.md) and [CUDA installation guide](docs/README_RTX5060.md) instead; do not replace its CUDA environment with this CPU setup.

```bash
cd fraudllm
conda env create -f environment.yml
conda activate fraudlm2
python -m pytest ../tests/fraudllm/test_guard.py ../tests/fraudllm/test_threshold_calculation.py -q
```

`environment.yml` installs Python 3.11 and a CPU build of PyTorch. For an NVIDIA GPU, use the `venv` steps in the [device guide](docs/DEVICE_GUIDE.md) instead.

## Device profiles

`run_device.py` runs the chat, training or the validation comparison with the settings of one device profile from `../configs/device_profiles/`: `cpu.json`, `colab.json` (Google Colab T4) or `rtx5060.json`. `device.json` names the active profile (`cpu` by default); `--profile` overrides it for one run.

```bash
python run_device.py check                    # active profile: device, PyTorch build, a test calculation
python run_device.py chat --profile cpu       # run-2 chat with the CPU settings
python run_device.py train --profile rtx5060  # new training run with configs/fraudllm/train_rtx5060_final_models.json
```

`Run_FraudLLM_Colab.ipynb` runs the same steps on Google Colab.

## Main commands

Run these from the `fraudllm/` folder with `fraudlm2` active. **Run 1** is the original BAF adapter `xl_r16_v1`; **run 2** is `xl_r16_multidata_5060_v1`, continued on the outputs of eight classifiers.

| Step | Run 1 (BAF) | Run 2 (eight classifiers) |
|---|---|---|
| Build data | `python -m preprocess_data.fetch_public`, then `python -m preprocess_data.build_sft` (rewrites the run-1 files in `data/`; see the script header) | `python preprocess_data/build_multisource_sft.py` (needs the private prediction files; see [RTX 5060 guide](docs/README_RTX5060.md#prepare-refreshed-data)) |
| Train | `python core/train_sft.py --config <settings.json>`; the completed run used a Kaggle T4 ([runbook](kaggle/RUNBOOK_G4.md)) | RTX 5060 only; see [RTX 5060 guide](docs/README_RTX5060.md#train-a-separate-refreshed-run) |
| Chat | `python chat_run1.py --adapter checkpoints/xl_r16_v1/lora_adapter.pt` ([chat notes](docs/README_chat_dev.md)) | `python chat.py --adapter checkpoints/xl_r16_multidata_5060_v1/lora_adapter.pt` ([chat guide](docs/README_RTX5060.md#chat)) |
| Evaluate | `python evaluation/run_eval.py --size gpt2-xl --adapter checkpoints/xl_r16_v1/lora_adapter.pt --split test` ([notes](evaluation/EVAL_NOTES.md)) | `python evaluation/compare_original_validation.py --device cpu` ([grounding status](../docs/ARCHITECTURE_AND_LOGS.md#final-grounding)) |

For a small CPU training smoke check without an existing adapter (first use may download pretrained weights):

```bash
python core/train_sft.py --size gpt2-small --max_train_rows 32 --max_steps 10 --micro_batch 2 --grad_accum 1 --eval_every 5 --run_id smoke
```

**Run-1 demo chat.** The original adapter is not stored in Git (see [distribution status](../docs/DISTRIBUTION.md)). If you have an authorised private copy, place it at `checkpoints/xl_r16_v1/lora_adapter.pt`, next to its matching `run_config.json`; `chat_run1.py` reads the model size from that configuration. Demo applications come from `data/ml_scores_months6_7_demo.csv`. GPT-2 XL downloads pretrained weights on first use. Its base weights alone take roughly 6 GB in fp32 or 3 GB in bf16; adapters, activations, caches and runtime add memory overhead. CPU responses can take seconds to minutes depending on hardware and token limits. Follow the device guide; CUDA is for an NVIDIA GPU, not the Mac. Then type `list`, `explain <application id>` or `help`.

## Start here

- [Device setup](docs/DEVICE_GUIDE.md)
- [Development conventions](docs/DEVELOPMENT.md)
- [Generated-example source metadata](docs/SOURCE_METADATA.md)
- [RTX 5060 setup and commands](docs/README_RTX5060.md)
- [Current grounding and evaluation status](../docs/ARCHITECTURE_AND_LOGS.md#final-grounding)
- [Data and model distribution status](../docs/DISTRIBUTION.md)
- [Original adapter evaluation](evaluation/EVAL_NOTES.md)

Open the repository folder in PyCharm and mark `fraudllm/` as a sources root. On an NVIDIA PC, install Python and a CUDA-compatible PyTorch build, then install `requirements-rtx5060.txt`. Run `python core/check_cuda.py` before training.

## Project layout

| Path (inside `fraudllm/`) | Contents |
|---|---|
| `chat.py` | Run-2 chat: prediction lookup and guarded answers for the eight ML projects (was `chat_multisource.py`) |
| `chat_run1.py` | Run-1 chat for the BAF demo applications (was `chat.py`) |
| `run_device.py` | Chat, training and comparison with a device profile |
| `core/` | GPT-2 architecture, LoRA, supervised fine-tuning, prompt formatting, safety checks, private transfer packaging (was `training_model/` and `utils/`) |
| `preprocess_data/` | Data preparation and the multi-source SFT builder |
| `data/` | Training data, grounding tables, EDA tables and data cards (was `dataset/` and `preprocessed/`); generated folders `data/multisource/`, `data/final_v2/`, `data/final/` and `data/final_predictions/` are Git-ignored |
| `evaluation/` | Evaluation scripts, protocols and aggregate results |
| `kaggle/` | Kaggle runbooks, job scripts and the generated single-file bundles (`make_bundle.py` rebuilds them) |
| `checkpoints/` | Local weights and training state; only the run-1 `run_config.json` is in Git |
| `docs/` | Device, chat and development guides |
| `../configs/fraudllm/` | Prediction registry and training configurations |
| `../configs/device_profiles/` | Device profiles (`cpu`, `colab`, `rtx5060`) and the active-profile selector |
| `../tests/fraudllm/` | FraudLM tests |

Run records (`evaluation/EVAL_NOTES.md`, `kaggle/RUNBOOK_*.md`, `kaggle/kernels/`, `evaluation/results/` and the logs in `../docs/ARCHITECTURE_AND_LOGS.md`) keep the folder names that were current when they were written; `../docs/MIGRATION_MAP.md` maps every old path to its new place. `configs/fraudllm/prediction_sources.json` changed only in its `prediction_file` paths (`preprocessed/` → `data/`), so `registry_sha256` values recorded before the move (`cf02eeb9…`) refer to the earlier bytes.

## Current model

The completed RTX run is `xl_r16_multidata_5060_v1`: 6,016 steps and final validation loss 0.0589 on a mostly templated set. That loss must not be compared directly with the original adapter's loss on a different dataset. Small context checks do not establish improved generalisation or retention of all original skills.

The current registry uses one frozen classifier per dataset. Model facts are read at runtime, not recalled from adapter weights. The completed adapter still contains older training facts; it has not been retrained on the refreshed data. The separate `train_rtx5060_final_models.json` configuration is for a future run.

On the same original 500 validation rows, original/continued adapter losses are 0.327504/0.336809; on 422 overlap-screened rows they are 0.379331/0.390314. Lower is better, so this diagnostic does not show improvement. Full results and limitations are in [grounding status](../docs/ARCHITECTURE_AND_LOGS.md#final-grounding). Final code checks before the move into this repository: 436 passed, one optional reference test skipped on the Mac. After the move (Windows, CPU, cached `gpt2-small` weights): 439 passed, 2 skipped (private generated data not installed; optional `transformers` reference test).

## Sources and limitations

Architecture and training references include Sebastian Raschka's *Build a Large Language Model (From Scratch)* and the [companion repository](https://github.com/rasbt/LLMs-from-scratch). GPT-2 pretrained weights originate from OpenAI. Source, dataset and licence records remain in `data/SOURCES.md` and the existing project documentation.

The sources have different redistribution conditions. Private data transfer is not permission to redistribute. The continued model Release is temporarily unpublished pending review. Neither the adapter nor its rule-based guard is suitable for autonomous financial decisions.
