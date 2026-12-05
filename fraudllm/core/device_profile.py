"""Device profiles for FraudLM: which device, dtype, answer length and training config a machine uses.

The profiles are JSON files in the repository's configs/device_profiles/ folder:
  cpu.json      any laptop or desktop CPU (fp32)
  colab.json    a Google Colab T4 GPU (fp16)
  rtx5060.json  the team's RTX 5060 8 GB PC (fp16)
  device.json   names the active profile, e.g. {"active_profile": "cpu"}
run_device.py --profile NAME picks a profile for one run; chat.py takes its defaults from the active one.
A profile's training_config path is relative to the fraudllm/ folder, because the runs start there.

It replaces the single configs/device.json that each FraudLM branch (pc-rtx5060, mac) used to carry.
"""
import json
from pathlib import Path

PROFILES = Path(__file__).resolve().parents[2] / 'configs' / 'device_profiles'


def available(folder=None):
    """Names of the profiles in the folder (every JSON file except the device.json selector)."""
    return sorted(p.stem for p in Path(folder or PROFILES).glob('*.json') if p.stem != 'device')


def load_profile(name=None, folder=None):
    """Return the named profile, or the active one from device.json; {} when there is no device.json."""
    folder = Path(folder or PROFILES)
    if name is None:
        selector = folder / 'device.json'
        if not selector.exists():
            return {}
        name = json.loads(selector.read_text())['active_profile']
    path = folder / f'{name}.json'
    if not path.exists():
        raise SystemExit(f'unknown device profile {name!r}; available: {", ".join(available(folder))}')
    return json.loads(path.read_text())
