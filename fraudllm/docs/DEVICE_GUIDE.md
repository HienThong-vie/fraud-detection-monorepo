# Device setup

FraudLM runs on three kinds of machine. Each has a profile in `configs/device_profiles/` (repository root):

| Profile | Device | Generation | Training configuration |
|---|---|---|---|
| `cpu` | any CPU (Mac, Windows, Linux) | fp32, 160 new tokens | `configs/fraudllm/train_cpu.json` |
| `colab` | Google Colab T4 GPU | fp16, 200 new tokens | `configs/fraudllm/train_colab_t4.json` (same settings as the RTX 5060 run, separate run ID) |
| `rtx5060` | the team's RTX 5060 8 GB PC | fp16, 200 new tokens | `configs/fraudllm/train_rtx5060_final_models.json` |

`device.json` names the active profile (`cpu` in Git). Change it on your machine, or pass `--profile <name>` to `run_device.py` for a single run. `chat.py` also takes its device, dtype and answer length from the active profile unless `--device`, `--dtype` or `--max-new-tokens` are given. Do not use a CUDA profile without working CUDA. The CPU and RTX 5060 profiles were the `mac` and `pc-rtx5060` branches of the original FraudLM repository; the Colab profile and notebook are new and have not yet been run on Colab.

## RTX 5060 PC: open in PyCharm

```powershell
cd fraudllm
py -3.11 -m venv .venv
.venv\Scripts\Activate.ps1
python -m pip install --upgrade pip
```

Install the CUDA-enabled PyTorch build from the [official installer](https://pytorch.org/get-started/locally/), then:

```powershell
python -m pip install -r requirements-rtx5060.txt
python run_device.py check --profile rtx5060
```

If your existing environment already trains successfully on the RTX 5060, reuse that interpreter rather than reinstalling it.

## Local inputs

Extract the privately supplied `fraudlm-device-inputs.zip` into `fraudllm/`. Archives made before the move into this repository use the old folder names; rename them after extracting (`dataset_final_v2/` → `data/final_v2/`, `dataset_multisource/` → `data/multisource/`, `checkpoint/` → `checkpoints/`). It supplies:

- `data/final_v2/`: refreshed SFT data and prediction store.
- `checkpoints/xl_r16_multidata_5060_v1/`: completed adapter and configuration.
- `checkpoints/xl_r16_v1/`: original adapter for comparison.
- `data/multisource/fraudlm_sft_train.json`: historical overlap-audit input.

The pretrained GPT-2 XL cache is downloaded on first load if absent; allow several GB of disk space. The archive is private, not a GitHub Release. Existing copies may be reused after checksum verification. Keep the entire input directory layout, not just the `.pt` file.

## Run

```powershell
python run_device.py chat --profile rtx5060
```

Try `datasets`, `facts baf_base`, then `list ieee_cis`. Copy a listed key into `explain <key>` or `ask <key> <question>`.

To start a **new** refreshed-data training run:

```powershell
python run_device.py train --profile rtx5060
```

Output: `checkpoints/xl_r16_final_models_5060_v1/`. Resume an interruption:

```powershell
python run_device.py train --profile rtx5060 --init_adapter= --resume auto
```

After that new run finishes, explicitly select its adapter:

```powershell
python run_device.py chat --profile rtx5060 --adapter checkpoints/xl_r16_final_models_5060_v1/lora_adapter.pt
```

For matched diagnostic validation loss:

```powershell
python run_device.py compare --profile rtx5060
```

This requires both adapters and historical audit inputs. It uses FP32 for a matched comparison; close other GPU applications. If 8 GB VRAM is insufficient, use `--profile cpu` rather than silently comparing different precisions.

Training is not required merely to test the existing completed adapter. Guard improvements apply immediately, but changed training data do not alter saved weights until a new run is trained.

See [grounding/evaluation status](../../docs/ARCHITECTURE_AND_LOGS.md#final-grounding) and [distribution restrictions](../../docs/DISTRIBUTION.md). The model Release remains a draft; do not publish the private input ZIP.
