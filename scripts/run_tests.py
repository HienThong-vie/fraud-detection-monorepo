"""Run the test groups, each in its own pytest process, and print one summary line per group.

  python scripts/run_tests.py                       # every ML group with this Python (fraudsuite)
  python scripts/run_tests.py ml projects/baf       # chosen groups
  python scripts/run_tests.py fraudllm --fraudllm-python C:/path/to/fraudlm2/python.exe
  python scripts/run_tests.py --list                # the groups
  python scripts/run_tests.py projects/ieee -- -k inference   # arguments after -- go to pytest

Groups:
  ml                 tests/ml: the frozen release of all eight datasets through the API
  projects/<dataset> tests/projects/<dataset>: that project's own package (one process per project,
                     because Sparkov, BankSim, ULB and Elliptic ship different packages called fraudbench)
  analysis           tests/analysis: helpers of the BAF analysis notebooks (needs nbformat)
  fraudllm           tests/fraudllm: FraudLM (needs the fraudlm2 environment: PyTorch, tiktoken)

"projects" stands for all eight project groups. With no group named, every group except fraudllm runs;
fraudllm runs when it is named or when --fraudllm-python is given. The exit code is 1 if a group fails.
"""
import argparse
import json
from pathlib import Path
import subprocess
import sys

REPO = Path(__file__).resolve().parents[1]
DATASETS = list(json.loads((REPO / 'configs' / 'datasets_registry.json').read_text(encoding='utf-8')))
GROUPS = {'ml': 'tests/ml', **{f'projects/{d}': f'tests/projects/{d}' for d in DATASETS},
          'analysis': 'tests/analysis', 'fraudllm': 'tests/fraudllm'}


def expand(names):
    """Turn the group names given on the command line into GROUPS keys, in a fixed order."""
    chosen = set()
    for name in names:
        name = name.strip('/').replace('\\', '/').removeprefix('tests/')
        if name == 'projects':
            chosen.update(k for k in GROUPS if k.startswith('projects/'))
        elif name in GROUPS:
            chosen.add(name)
        else:
            raise SystemExit(f'unknown group {name!r}; see --list')
    return [k for k in GROUPS if k in chosen]


def run(group, python, extra, show_output):
    """Run one group; return (passed, summary line)."""
    command = [python, '-m', 'pytest', '-q', '-p', 'no:cacheprovider', GROUPS[group], *extra]
    result = subprocess.run(command, cwd=REPO, capture_output=True, text=True, encoding='utf-8', errors='replace')
    lines = [line for line in result.stdout.splitlines() if line.strip()]
    if show_output or result.returncode not in (0, 5):
        print(result.stdout + result.stderr)
    summary = lines[-1].strip('= ') if lines else (result.stderr.strip().splitlines() or ['no output'])[-1]
    return result.returncode == 0, summary


def main(argv=None):
    argv = sys.argv[1:] if argv is None else argv
    extra = argv[argv.index('--') + 1:] if '--' in argv else []
    argv = argv[:argv.index('--')] if '--' in argv else argv
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument('groups', nargs='*', help='groups to run (default: all except fraudllm)')
    parser.add_argument('--fraudllm-python', help='Python of the fraudlm2 environment for the fraudllm group')
    parser.add_argument('--show-output', action='store_true', help='print the full pytest output of every group')
    parser.add_argument('--list', action='store_true', help='print the groups and stop')
    args = parser.parse_args(argv)
    if args.list:
        print('\n'.join(GROUPS))
        return 0
    groups = expand(args.groups) if args.groups else [k for k in GROUPS if k != 'fraudllm']
    if args.fraudllm_python and 'fraudllm' not in groups:
        groups.append('fraudllm')
    results = []
    for group in groups:
        python = args.fraudllm_python if group == 'fraudllm' and args.fraudllm_python else sys.executable
        print(f'running {group} ...', flush=True)
        results.append((group, *run(group, python, extra, args.show_output)))
    print()
    width = max(len(group) for group, _, _ in results)
    for group, passed, summary in results:
        print(f'{"PASS" if passed else "FAIL"}  {group:<{width}}  {summary}')
    return 0 if all(passed for _, passed, _ in results) else 1


if __name__ == '__main__':
    sys.exit(main())
