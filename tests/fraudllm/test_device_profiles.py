"""Device launchers share code while keeping CPU and CUDA runtime settings separate."""
import json
from pathlib import Path
import zipfile

import pytest
import torch

import run_device
from core import package_pc_inputs as packaging


@pytest.mark.parametrize('device,dtype,config', [('cpu','fp32','../configs/fraudllm/train_cpu.json'),
                                               ('cuda','fp16','../configs/fraudllm/train_rtx5060_final_models.json')])
def test_device_launcher_arguments(tmp_path, monkeypatch, device, dtype, config):
    # profiles folder = configs/device_profiles/: <name>.json plus device.json naming the active one
    profile = dict(name=device, device=device, dtype=dtype, training_config=config, max_new_tokens=160)
    (tmp_path/f'{device}.json').write_text(json.dumps(profile))
    (tmp_path/'device.json').write_text(json.dumps({'active_profile': device}))
    monkeypatch.setattr(run_device, 'PROFILES', tmp_path)
    monkeypatch.setattr(torch.cuda, 'is_available', lambda:True)
    commands = []
    monkeypatch.setattr(run_device.subprocess, 'call', lambda command, **kw: commands.append(command) or 0)
    assert run_device.main(['chat']) == 0
    assert commands[-1][commands[-1].index('--device')+1] == device
    assert commands[-1][commands[-1].index('--dtype')+1] == dtype
    assert run_device.main(['train']) == 0 and config in commands[-1]
    assert run_device.main(['compare']) == 0 and commands[-1][-1] == device


def test_cpu_and_cuda_training_configs_have_separate_run_outputs():
    repo = Path(__file__).resolve().parents[2]
    mac = json.loads((repo/'configs/fraudllm/train_cpu.json').read_text())
    pc = json.loads((repo/'configs/fraudllm/train_rtx5060_final_models.json').read_text())
    assert mac['run_id'] != pc['run_id']
    assert mac['base_dtype']=='fp32' and not mac['amp']
    assert pc['base_dtype']=='fp16' and pc['amp']
    assert mac['data_dir'] == pc['data_dir'] == 'data/final_v2'


def test_private_package_carries_optional_comparison_inputs(tmp_path, monkeypatch):
    monkeypatch.setattr(packaging, 'ROOT', tmp_path)
    files = ['data/final_v2/fraudlm_sft_train.json', 'data/final_v2/fraudlm_sft_val.json',
             'data/final_v2/fraudlm_sft_test.json', 'data/final_v2/prediction_store.jsonl',
             'data/final_v2/build_manifest.json', 'checkpoints/completed/lora_adapter.pt',
             'checkpoints/completed/run_config.json', 'data/multisource/fraudlm_sft_train.json',
             'checkpoints/xl_r16_v1/lora_adapter.pt', 'checkpoints/xl_r16_v1/run_config.json']
    for name in files:
        path = tmp_path/name
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text('{}')
    archive = packaging.package(tmp_path/'checkpoints/completed/lora_adapter.pt', tmp_path/'inputs.zip',
                                tmp_path/'data/final_v2', evaluation_inputs=True)
    with zipfile.ZipFile(archive) as zipped:
        assert zipped.testzip() is None and set(files).issubset(zipped.namelist())
    with pytest.raises(FileExistsError):
        packaging.package(tmp_path/'checkpoints/completed/lora_adapter.pt', archive, tmp_path/'data/final_v2')
