"""Pytest setup: add project root to PYTHONPATH for `src` imports."""

import sys
from pathlib import Path

import pytest

_project_root = Path(__file__).resolve().parent.parent
if str(_project_root) not in sys.path:
    sys.path.insert(0, str(_project_root))


@pytest.fixture
def data_dir() -> Path:
    return _project_root / "data"
