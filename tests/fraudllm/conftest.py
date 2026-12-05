"""Test setup for FraudLM (fraudllm/).

The tests import FraudLM's scripts and packages (chat, chat_run1, run_device, core, evaluation, kaggle) by
name and start from the fraudllm/ folder, as they did when tests/ sat inside the FraudLM repository.
Run them in their own pytest process with the FraudLM environment (scripts/run_tests.py does this).
"""
import sys
from pathlib import Path

import pytest

FRAUDLLM = Path(__file__).resolve().parents[2] / 'fraudllm'
sys.path.insert(0, str(FRAUDLLM))


@pytest.fixture(autouse=True)
def run_from_fraudllm_folder(monkeypatch):
    """Each test starts in fraudllm/, like the original repository root."""
    monkeypatch.chdir(FRAUDLLM)
