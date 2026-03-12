"""Tests para el script generate_schema_report."""

import importlib.util
import json
from pathlib import Path

import pytest

_PROJECT = Path(__file__).resolve().parent.parent


def test_generate_schema_report_creates_file(tmp_path):
    """El script genera el JSON en data/reports/."""
    raw_dir = tmp_path / "data" / "raw" / "testsource"
    raw_dir.mkdir(parents=True)
    (raw_dir / "sample.json").write_text('[{"id": 1, "name": "a"}, {"id": 2}]')

    spec = importlib.util.spec_from_file_location(
        "gen_report",
        _PROJECT / "scripts" / "generate_schema_report.py",
    )
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)

    exit_code = mod.main(base_dir=tmp_path, source="testsource")
    assert exit_code == 0

    report_path = tmp_path / "data" / "reports" / "schema_report_testsource.json"
    assert report_path.exists()
    data = json.loads(report_path.read_text(encoding="utf-8"))
    assert data["record_count"] == 2
    assert "id" in data["fields"]
    assert "name" in data["fields"]


def test_generate_schema_report_missing_dir_returns_1(tmp_path):
    """Si la carpeta raw no existe, sale con código 1."""
    spec = importlib.util.spec_from_file_location(
        "gen_report",
        _PROJECT / "scripts" / "generate_schema_report.py",
    )
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)

    exit_code = mod.main(base_dir=tmp_path, source="no_existe")
    assert exit_code == 1
