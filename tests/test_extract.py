"""Tests de extract."""

import json
from pathlib import Path

import pytest

from src.extract import _normalize_to_records, extract_records


def test_normalize_single_dict():
    """Caso A: dict → [dict]."""
    data = {"id": 1, "name": "test"}
    assert _normalize_to_records(data) == [data]


def test_normalize_list_of_dicts():
    """Caso B: lista de dicts → misma lista."""
    data = [{"id": 1}, {"id": 2}]
    assert _normalize_to_records(data) == data


def test_normalize_empty_list():
    """Lista vacía → lista vacía."""
    assert _normalize_to_records([]) == []


def test_normalize_list_ignores_non_dicts():
    """En una lista, solo se conservan los dicts."""
    data = [{"a": 1}, 42, "x", {"b": 2}]
    assert _normalize_to_records(data) == [{"a": 1}, {"b": 2}]


def test_normalize_other_types_return_empty():
    """Otros tipos (str, int, etc) → lista vacía."""
    assert _normalize_to_records("foo") == []
    assert _normalize_to_records(42) == []
    assert _normalize_to_records(None) == []


def test_extract_records_list_files(data_dir: Path):
    """Lista archivos .json y extrae registros de lista de dicts."""
    raw_dir = data_dir / "raw" / "ecommerce_orders"
    records = extract_records(raw_dir)
    assert len(records) >= 3  # orders_2026_03_01 tiene 3, orders_2026_03_02 tiene más
    assert all(isinstance(r, dict) for r in records)


def test_extract_records_single_dict(tmp_path: Path):
    """Caso A: archivo con un solo dict devuelve [dict]."""
    single = {"order_id": 99, "status": "pending"}
    (tmp_path / "single.json").write_text(json.dumps(single), encoding="utf-8")
    records = extract_records(tmp_path)
    assert records == [single]


def test_extract_records_multiple_files(tmp_path: Path):
    """Múltiples archivos se combinan en una lista plana."""
    (tmp_path / "a.json").write_text(json.dumps([{"id": 1}]), encoding="utf-8")
    (tmp_path / "b.json").write_text(json.dumps({"id": 2}), encoding="utf-8")
    records = extract_records(tmp_path)
    assert len(records) == 2
    assert records[0]["id"] == 1
    assert records[1]["id"] == 2


def test_extract_records_empty_dir(tmp_path: Path):
    """Carpeta vacía → lista vacía."""
    assert extract_records(tmp_path) == []


def test_extract_records_nonexistent_dir():
    """Carpeta inexistente → lista vacía (y log warning)."""
    result = extract_records(Path("/nonexistent/fake/path/12345"))
    assert result == []


def test_extract_records_skips_invalid_json(tmp_path: Path, caplog):
    """Archivo con JSON inválido se salta; se registra el error."""
    (tmp_path / "valid.json").write_text(json.dumps({"id": 1}), encoding="utf-8")
    (tmp_path / "invalid.json").write_text("{ broken json }", encoding="utf-8")
    records = extract_records(tmp_path)
    assert len(records) == 1
    assert records[0]["id"] == 1
    assert "Error parseando" in caplog.text
