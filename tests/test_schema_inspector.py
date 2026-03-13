"""Tests for schema_inspector."""

import json
from pathlib import Path

import pytest

from src.schema_inspector import inspect_schema, save_schema_report


def test_inspect_schema_empty():
    """Empty list returns record_count=0 and empty fields."""
    report = inspect_schema([])
    assert report == {"record_count": 0, "fields": {}}


def test_inspect_schema_single_record():
    """Single record reports expected keys and inferred types."""
    records = [{"order_id": 1001, "customer": {"id": 12}, "items": [{"sku": "A1"}]}]
    report = inspect_schema(records)
    assert report["record_count"] == 1
    assert "order_id" in report["fields"]
    assert report["fields"]["order_id"]["types"] == ["int"]
    assert report["fields"]["customer"]["types"] == ["dict"]
    assert report["fields"]["items"]["types"] == ["list"]
    assert report["fields"]["order_id"]["present_count"] == 1
    assert report["fields"]["order_id"]["missing_count"] == 0


def test_inspect_schema_missing_fields():
    """Fields missing in some records increase missing_count."""
    records = [
        {"id": 1, "name": "a"},
        {"id": 2},
        {"id": 3, "name": "c"},
    ]
    report = inspect_schema(records)
    assert report["record_count"] == 3
    assert report["fields"]["name"]["present_count"] == 2
    assert report["fields"]["name"]["missing_count"] == 1


def test_inspect_schema_multiple_types():
    """Mixed field types are all listed in the schema profile."""
    records = [
        {"x": 1},
        {"x": "hello"},
        {"x": 3.14},
    ]
    report = inspect_schema(records)
    assert sorted(report["fields"]["x"]["types"]) == ["float", "int", "str"]


def test_inspect_schema_null_values():
    """None values are reported as null type."""
    records = [{"optional": None}]
    report = inspect_schema(records)
    assert report["fields"]["optional"]["types"] == ["null"]


def test_save_schema_report_creates_file(tmp_path):
    """Schema report JSON is written to the expected path."""
    report = {"record_count": 2, "fields": {"id": {"types": ["int"], "present_count": 2, "missing_count": 0}}}
    out = save_schema_report(report, "test_source", reports_dir=tmp_path)
    assert out == tmp_path / "schema_report_test_source.json"
    assert out.exists()
    loaded = json.loads(out.read_text(encoding="utf-8"))
    assert loaded == report


def test_save_schema_report_creates_dir(tmp_path):
    """Reports directory is created when missing."""
    reports_sub = tmp_path / "reports" / "nested"
    save_schema_report({"record_count": 0, "fields": {}}, "x", reports_dir=reports_sub)
    assert (reports_sub / "schema_report_x.json").exists()


def test_inspect_extract_ecommerce(data_dir):
    """Extract + inspect integration using real ecommerce sample data."""
    from src.extract import extract_records

    raw_dir = data_dir / "raw" / "ecommerce_orders"
    records = extract_records(raw_dir)
    report = inspect_schema(records)
    assert report["record_count"] > 0
    assert "order_id" in report["fields"]
    assert "customer" in report["fields"]
    assert "items" in report["fields"]
    assert "dict" in report["fields"]["customer"]["types"]
    assert "list" in report["fields"]["items"]["types"]
    assert report["fields"]["shipping_address"]["missing_count"] >= 1
