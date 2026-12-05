"""Test setup for the handbook project's own package (projects/handbook/models/).

Runs the tests the way the original standalone repo did: the package is importable and the working
directory is the project folder, so relative paths such as configs/training.json resolve. Run these
tests in their own pytest process (scripts/run_tests.py does this), because four projects ship
different packages with the same name (fraudbench).
"""
import sys
from pathlib import Path

import pytest

REPO = Path(__file__).resolve().parents[3]
PROJECT = REPO / 'projects' / 'handbook'
sys.path.insert(0, str(PROJECT / 'models'))


@pytest.fixture(autouse=True)
def run_from_project_folder(monkeypatch):
    """Each test starts in projects/handbook/, like the original repo root."""
    monkeypatch.chdir(PROJECT)
