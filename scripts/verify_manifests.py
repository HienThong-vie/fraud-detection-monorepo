"""Check files against the SHA-256 checksums recorded in the repository's manifests.

Run from the repository root with any Python 3.10+ (standard library only):

  python scripts/verify_manifests.py                 # every group
  python scripts/verify_manifests.py --group models  # only the frozen models (fast)
  python scripts/verify_manifests.py --list          # what each group checks

Groups:
  models    frozen champions named in configs/final_models.json, the BAF production model, and that the
            final-data manifests and the FraudLM prediction registry name the same champions. These files
            are in Git, so a missing file is an error.
  final     final-model CSV exports (projects/<dataset>/data/final/). Generated locally, not in Git.
  raw       original downloaded files in projects/<dataset>/data/raw/. Not in Git; hashing them takes a while.
  fraudllm  the run-2 FraudLM adapter (fraudllm/checkpoints/xl_r16_multidata_5060_v1/). Private, not in Git.

Results: OK, MISMATCH (file differs from the record), MISSING (file not installed; an error only in the
models group) and INFO. The exit code is 1 when there is a MISMATCH or a missing Git-tracked file.
CSV exports written on Windows or with another pandas version can differ byte-for-byte from the record
even when the data are the same (line endings, number formatting); the prepared-workflow scripts check
the data themselves.
"""
import argparse
import hashlib
import json
from pathlib import Path
import sys

REPO = Path(__file__).resolve().parents[1]
GROUPS = ('models', 'final', 'raw', 'fraudllm')


def sha256(path):
    """SHA-256 of a file, read in 1 MiB blocks so large CSV files do not fill the memory."""
    digest = hashlib.sha256()
    with open(path, 'rb') as handle:
        for block in iter(lambda: handle.read(1 << 20), b''):
            digest.update(block)
    return digest.hexdigest()


def load(relative):
    return json.loads((REPO / relative).read_text(encoding='utf-8'))


class Report:
    """Collects one line per check and decides the exit code."""

    def __init__(self):
        self.counts = {'OK': 0, 'MISMATCH': 0, 'MISSING': 0, 'INFO': 0}
        self.errors = 0

    def line(self, status, label, detail=''):
        self.counts[status] += 1
        print(f'  {status:<8} {label}' + (f'  ({detail})' if detail else ''))

    def file(self, relative, expected, label=None, required=False, size=None):
        """Compare one file with its recorded checksum (and size, when recorded)."""
        path = REPO / relative
        label = label or relative
        if not path.exists():
            self.line('MISSING', label, 'tracked in Git' if required else 'not installed')
            self.errors += required
            return
        if size is not None and path.stat().st_size != size:
            self.line('MISMATCH', label, f'{path.stat().st_size:,} bytes, recorded {size:,}')
            self.errors += 1
            return
        actual = sha256(path)
        if actual == expected:
            self.line('OK', label)
        else:
            self.line('MISMATCH', label, f'sha256 {actual[:12]}..., recorded {expected[:12]}...')
            self.errors += 1

    def same(self, label, value, expected):
        """Compare two recorded values (one manifest against another)."""
        if value == expected:
            self.line('OK', label)
        else:
            self.line('MISMATCH', label, f'{str(value)[:12]}... vs {str(expected)[:12]}...')
            self.errors += 1


def check_models(report):
    champions = load('configs/final_models.json')['datasets']
    for dataset, selected in champions.items():
        report.file(selected['checkpoint'], selected['checkpoint_sha256'],
                    f'{dataset}: champion {selected["checkpoint"]}', required=True)
    card = load('projects/baf/models/checkpoints/model_card.json')
    report.file('projects/baf/models/checkpoints/production_model.joblib', card['production_sha256'],
                'baf: production_model.joblib (model_card.json)', required=True)
    report.same('baf: model card names the frozen champion', card['source_sha256'], champions['baf']['checkpoint_sha256'])
    for dataset in champions:
        if dataset == 'baf':
            continue
        manifest = load(f'projects/{dataset}/data/final/manifest.json')
        report.same(f'{dataset}: data/final/manifest.json names the frozen champion',
                    manifest['checkpoint_sha256'], champions[dataset]['checkpoint_sha256'])
    by_checksum = {selected['checkpoint_sha256']: dataset for dataset, selected in champions.items()}
    for source in load('configs/fraudllm/prediction_sources.json')['sources']:
        dataset = by_checksum.get(source.get('model_sha256'))
        if dataset:
            report.line('OK', f'FraudLM registry {source["id"]}: model is the {dataset} champion')
        else:
            report.line('MISMATCH', f'FraudLM registry {source["id"]}: model is not a current champion')
            report.errors += 1


def check_final(report):
    champions = load('configs/final_models.json')['datasets']
    baf = load('projects/baf/data/final/Base_v4_final_model_data_manifest.json')
    report.file('projects/baf/data/final/Base_v4_final_model_data.csv', baf['csv_sha256'], size=baf['csv_bytes'])
    for dataset in champions:
        if dataset == 'baf':
            continue
        manifest = load(f'projects/{dataset}/data/final/manifest.json')
        report.file(f'projects/{dataset}/data/final/model_data.csv', manifest['csv_sha256'], size=manifest['csv_bytes'])


def check_raw(report):
    for profile in load('projects/baf/results/legacy/profiling/profile_manifest.json')['profiles']:
        report.file(f'projects/baf/data/raw/{profile["file"]}', profile['sha256'])
    for name, record in load('projects/ieee/results/dataset_profile.json')['files'].items():
        report.file(f'projects/ieee/data/raw/{name}', record['sha256'], size=record['size_bytes'])
    paysim = load('projects/paysim/results/dataset_profile.json')
    report.file(f'projects/paysim/data/raw/{paysim["file"]}', paysim['sha256'], size=paysim['file_size_bytes'])
    handbook = load('projects/handbook/results/dataset_profile.json')['files']
    present = [r for r in handbook if (REPO / 'projects/handbook/data/raw' / r['name']).exists()]
    if not present:
        report.line('MISSING', f'projects/handbook/data/raw/*.pkl ({len(handbook)} daily files)', 'not installed')
    for record in present:
        report.file(f'projects/handbook/data/raw/{record["name"]}', record['sha256'], size=record['size_bytes'])
    report.line('INFO', 'Sparkov, BankSim, ULB and Elliptic raw files', 'no checksum recorded for them')


def check_fraudllm(report):
    folder = 'fraudllm/evaluation/rtx5060/xl_r16_multidata_5060_v1'
    record = load(f'{folder}/artifact_manifest.json')
    for name, entry in record['files'].items():
        report.file(f'fraudllm/checkpoints/{record["run_id"]}/{name}', entry['sha256'], size=entry.get('bytes'))


CHECKS = {'models': check_models, 'final': check_final, 'raw': check_raw, 'fraudllm': check_fraudllm}


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument('--group', choices=GROUPS, action='append', help='check only this group (repeatable)')
    parser.add_argument('--list', action='store_true', help='print the groups and stop')
    args = parser.parse_args(argv)
    if args.list:
        print(__doc__.split('Groups:')[1].split('Results:')[0].rstrip())
        return 0
    report = Report()
    for group in args.group or GROUPS:
        print(f'[{group}]')
        CHECKS[group](report)
    summary = ', '.join(f'{count} {status}' for status, count in report.counts.items() if count)
    print(f'\n{summary}; {"no problems" if not report.errors else f"{report.errors} problem(s)"}')
    return 1 if report.errors else 0


if __name__ == '__main__':
    sys.exit(main())
