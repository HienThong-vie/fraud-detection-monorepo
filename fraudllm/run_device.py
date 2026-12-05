"""Run FraudLM with a device profile using this Python interpreter.

  python fraudllm/run_device.py check                   # active profile (configs/device_profiles/device.json)
  python fraudllm/run_device.py chat --profile cpu      # or colab / rtx5060
Profiles: configs/device_profiles/ at the repository root (see core/device_profile.py).
"""
import argparse
import os
from pathlib import Path
import subprocess
import sys

ROOT = Path(__file__).resolve().parent
sys.path.insert(0, str(ROOT))
from core.device_profile import PROFILES, available, load_profile  # noqa: E402


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument('action', choices=['check', 'chat', 'train', 'compare'])
    parser.add_argument('--profile', help=f'device profile ({", ".join(available())}); default: the one named in device.json')
    args, extra = parser.parse_known_args(argv)
    profile = load_profile(args.profile, PROFILES)
    if not profile:
        raise SystemExit(f'no device profile: add {PROFILES / "device.json"} or pass --profile')
    if args.action == 'check':
        import torch
        print('Profile:', profile['name'])
        print('Python:', sys.executable)
        print('PyTorch:', torch.__version__)
        print('Configured device:', profile['device'])
        if profile['device'] == 'cuda':
            if not torch.cuda.is_available():
                raise SystemExit('CUDA unavailable; install a compatible PyTorch CUDA build before using this profile.')
            print('GPU:', torch.cuda.get_device_name(0))
        x = torch.ones((8, 8), device=profile['device'])
        assert float((x@x).mean()) == 8.
        print('Device calculation: OK')
        return 0
    commands = {
        'chat': ['chat.py', '--adapter', 'checkpoints/xl_r16_multidata_5060_v1/lora_adapter.pt',
                 '--device', profile['device'], '--dtype', profile['dtype'], '--max-new-tokens', str(profile['max_new_tokens'])],
        'train': ['core/train_sft.py', '--config', profile['training_config']],
        'compare': ['evaluation/compare_original_validation.py', '--device', profile['device']],
    }
    if profile['device'] == 'cuda':
        import torch
        if not torch.cuda.is_available():
            raise SystemExit('CUDA unavailable. Use --profile cpu, or fix the CUDA installation.')
    environment = os.environ.copy()
    if profile['device'] == 'cpu':
        for name in ('OMP_NUM_THREADS', 'MKL_NUM_THREADS', 'VECLIB_MAXIMUM_THREADS'):
            environment.setdefault(name, '4')
    return subprocess.call([sys.executable, *commands[args.action], *extra], cwd=ROOT, env=environment)


if __name__ == '__main__':
    raise SystemExit(main())
