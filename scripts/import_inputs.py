"""Put downloaded datasets and the private FraudLM inputs where the code expects them.

Run from the repository root with any Python 3.10+ (standard library only):

  python scripts/import_inputs.py --from D:/Downloads                       # find raw dataset files
  python scripts/import_inputs.py --from archive.zip --from fraudTrain.csv   # files, folders or ZIPs
  python scripts/import_inputs.py --fraudllm-archive fraudlm-device-inputs.zip
  python scripts/import_inputs.py --list                                     # the file names it looks for

Raw datasets: every folder given with --from is searched (with its subfolders), and so is every ZIP
file in it, for the file names in RAW_FILES below. Each file found is copied to
projects/<dataset>/data/raw/. A destination that already exists with the same size is left alone
(use --overwrite to replace it). --link makes hard links instead of copies when source and
repository are on the same drive, which saves disk space for the large CSV files.

FraudLM inputs: the private ZIP made by fraudllm/core/package_pc_inputs.py is extracted into
fraudllm/. Archives made before the move into this repository use the old folder names; they are
mapped to the new ones (dataset_final_v2/ -> data/final_v2/, dataset_multisource/ -> data/multisource/,
checkpoint/ -> checkpoints/, ...). When the archive carries PRIVATE_INPUTS_MANIFEST.json, every
extracted file is checked against its SHA-256.

--dry-run prints what would happen and changes nothing. Afterwards, check the files with
python scripts/verify_manifests.py --group raw (or --group fraudllm).
"""
import argparse
import hashlib
import json
import os
from pathlib import Path, PurePosixPath
import re
import shutil
import sys
import zipfile

REPO = Path(__file__).resolve().parents[1]

# The original file names of each dataset, as the download scripts and data loaders expect them.
RAW_FILES = {
    'baf': ['Base.csv', 'Variant I.csv', 'Variant II.csv', 'Variant III.csv', 'Variant IV.csv', 'Variant V.csv'],
    'ieee': ['train_transaction.csv', 'train_identity.csv', 'test_transaction.csv', 'test_identity.csv',
             'sample_submission.csv'],
    'paysim': ['PS_20174392719_1491204439457_log.csv'],
    'sparkov': ['fraudTrain.csv', 'fraudTest.csv'],
    'banksim': ['bs140513_032310.csv'],
    'ulb': ['creditcard.csv'],
    'elliptic': ['elliptic_txs_features.csv', 'elliptic_txs_classes.csv', 'elliptic_txs_edgelist.csv'],
}
HANDBOOK_DAY = re.compile(r'^\d{4}-\d{2}-\d{2}\.pkl$')   # Fraud Detection Handbook: one pickle per day
BY_NAME = {name: dataset for dataset, names in RAW_FILES.items() for name in names}

# Old FraudLM folder names (before this repository) and their new places inside fraudllm/.
OLD_FRAUDLLM_FOLDERS = [('dataset_final_v2/', 'data/final_v2/'), ('dataset_multisource/', 'data/multisource/'),
                        ('dataset_final/', 'data/final/'), ('preprocessed/', 'data/'), ('dataset/', 'data/'),
                        ('checkpoint/', 'checkpoints/')]
FRAUDLLM_TARGETS = ('data/', 'checkpoints/', 'evaluation/')   # the only folders the archive may write to
MANIFEST_NAME = 'PRIVATE_INPUTS_MANIFEST.json'


def dataset_of(name):
    """The dataset a raw file belongs to, or None when the name is not one of ours."""
    if name in BY_NAME:
        return BY_NAME[name]
    return 'handbook' if HANDBOOK_DAY.match(name) else None


def sha256(path):
    digest = hashlib.sha256()
    with open(path, 'rb') as handle:
        for block in iter(lambda: handle.read(1 << 20), b''):
            digest.update(block)
    return digest.hexdigest()


class Importer:
    def __init__(self, dry_run=False, overwrite=False, link=False):
        self.dry_run, self.overwrite, self.link = dry_run, overwrite, link
        self.placed = self.skipped = 0

    def _destination(self, name):
        return REPO / 'projects' / dataset_of(name) / 'data' / 'raw' / name

    def _keep_existing(self, destination, size):
        if destination.exists() and destination.stat().st_size == size and not self.overwrite:
            print(f'  present  {destination.relative_to(REPO).as_posix()}')
            self.skipped += 1
            return True
        return False

    def from_file(self, source):
        destination = self._destination(source.name)
        if self._keep_existing(destination, source.stat().st_size):
            return
        action = 'link' if self.link else 'copy'
        print(f'  {action:<8} {source} -> {destination.relative_to(REPO).as_posix()}')
        self.placed += 1
        if self.dry_run:
            return
        destination.parent.mkdir(parents=True, exist_ok=True)
        if destination.exists():
            destination.unlink()
        if self.link:
            try:
                os.link(source, destination)
                return
            except OSError as error:            # another drive, or a file system without hard links
                print(f'           hard link failed ({error.strerror}); copying instead')
        shutil.copy2(source, destination)

    def from_zip(self, archive_path):
        with zipfile.ZipFile(archive_path) as archive:
            for member in archive.infolist():
                name = PurePosixPath(member.filename).name   # only the base name is used: no paths from the ZIP
                if member.is_dir() or dataset_of(name) is None:
                    continue
                destination = self._destination(name)
                if self._keep_existing(destination, member.file_size):
                    continue
                print(f'  extract  {archive_path.name}:{member.filename} -> {destination.relative_to(REPO).as_posix()}')
                self.placed += 1
                if self.dry_run:
                    continue
                destination.parent.mkdir(parents=True, exist_ok=True)
                partial = destination.with_name(destination.name + '.partial')
                with archive.open(member) as source, open(partial, 'wb') as target:
                    shutil.copyfileobj(source, target, 1 << 20)
                partial.replace(destination)

    def scan(self, source):
        source = Path(source).expanduser().resolve()
        if not source.exists():
            raise SystemExit(f'not found: {source}')
        if REPO in source.parents or source == REPO:
            raise SystemExit(f'{source} is inside the repository; give the folder you downloaded to')
        candidates = [source] if source.is_file() else sorted(p for p in source.rglob('*') if p.is_file())
        for path in candidates:
            if path.suffix.lower() == '.zip' and zipfile.is_zipfile(path):
                self.from_zip(path)
            elif dataset_of(path.name):
                self.from_file(path)


def fraudllm_target(member_name):
    """New path inside fraudllm/ for an archive member, or None if the member must not be written."""
    name = member_name.replace('\\', '/')
    parts = PurePosixPath(name).parts
    if name.startswith('/') or '..' in parts or (parts and ':' in parts[0]):
        return None
    for old, new in OLD_FRAUDLLM_FOLDERS:
        if name.startswith(old):
            name = new + name[len(old):]
            break
    return name if name.startswith(FRAUDLLM_TARGETS) else None


def import_fraudllm(archive_path, dry_run=False, overwrite=False):
    """Extract the private FraudLM archive into fraudllm/ and check it against its own manifest."""
    root = REPO / 'fraudllm'
    problems = 0
    with zipfile.ZipFile(archive_path) as archive:
        names = archive.namelist()
        recorded = {}
        if MANIFEST_NAME in names:
            files = json.loads(archive.read(MANIFEST_NAME))['files']
            recorded = {fraudllm_target(k): v for k, v in files.items()}
        for member in archive.infolist():
            if member.is_dir() or member.filename == MANIFEST_NAME:
                continue
            target = fraudllm_target(member.filename)
            if target is None:
                print(f'  refuse   {member.filename} (outside data/, checkpoints/ and evaluation/)')
                problems += 1
                continue
            destination = root / target
            if destination.exists() and not overwrite:
                print(f'  present  fraudllm/{target} (use --overwrite to replace it)')
                continue
            print(f'  extract  {member.filename} -> fraudllm/{target}')
            if dry_run:
                continue
            destination.parent.mkdir(parents=True, exist_ok=True)
            with archive.open(member) as source, open(destination, 'wb') as out:
                shutil.copyfileobj(source, out, 1 << 20)
            expected = recorded.get(target)
            if expected and sha256(destination) != expected:
                print(f'  MISMATCH fraudllm/{target} differs from {MANIFEST_NAME}')
                problems += 1
    if not recorded:
        print(f'  note: the archive has no {MANIFEST_NAME}, so the files were not checked')
    return problems


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument('--from', dest='sources', action='append', default=[], metavar='PATH',
                        help='a downloaded file, folder or ZIP with raw dataset files (repeatable)')
    parser.add_argument('--fraudllm-archive', type=Path, help='the private FraudLM inputs ZIP')
    parser.add_argument('--link', action='store_true', help='hard-link raw files instead of copying them')
    parser.add_argument('--overwrite', action='store_true', help='replace files that are already in place')
    parser.add_argument('--dry-run', action='store_true', help='show what would happen; change nothing')
    parser.add_argument('--list', action='store_true', help='print the expected raw file names and stop')
    args = parser.parse_args(argv)
    if args.list:
        for dataset, names in RAW_FILES.items():
            print(f'{dataset:<9} projects/{dataset}/data/raw/: {", ".join(names)}')
        print('handbook  projects/handbook/data/raw/: one YYYY-MM-DD.pkl file per simulated day')
        return 0
    if not args.sources and not args.fraudllm_archive:
        parser.error('give --from, --fraudllm-archive or --list')
    problems = 0
    if args.sources:
        importer = Importer(args.dry_run, args.overwrite, args.link)
        for source in args.sources:
            print(f'[raw data from {source}]')
            importer.scan(source)
        verb = 'would place' if args.dry_run else 'placed'
        print(f'{verb} {importer.placed} file(s); {importer.skipped} already in place')
    if args.fraudllm_archive:
        print(f'[FraudLM inputs from {args.fraudllm_archive}]')
        problems = import_fraudllm(args.fraudllm_archive, args.dry_run, args.overwrite)
    return 1 if problems else 0


if __name__ == '__main__':
    sys.exit(main())
