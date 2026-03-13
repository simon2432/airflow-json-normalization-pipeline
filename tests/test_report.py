"""Tests for report."""

import json
from pathlib import Path

import pytest

from src.explode import ExplodeResult
from src.report import generate_run_report


def test_generate_run_report_creates_file(tmp_path):
    """Writes JSON report to run_report_{source}.json."""
    result = ExplodeResult(
        root_records=[{"order_id": 1, "total": 99}],
        child_tables={"orders_items": [{"parent_id": 1, "sku": "A", "qty": 2}]},
    )
    path = generate_run_report(
        source_name="ecommerce_orders",
        file_count=2,
        input_record_count=5,
        result=result,
        root_table="orders",
        reports_dir=tmp_path,
    )
    assert path == tmp_path / "run_report_ecommerce_orders.json"
    assert path.exists()

    data = json.loads(path.read_text(encoding="utf-8"))
    assert data["source_name"] == "ecommerce_orders"
    assert data["file_count"] == 2
    assert data["input_record_count"] == 5
    assert data["root_output_count"] == 1
    assert data["rejected_root_count"] == 0
    assert data["rejected_child_count"] == 0
    assert data["root_table"] == "orders"
    assert data["child_row_counts"] == {"orders_items": 1}
    assert "order_id" in data["root_columns"]
    assert "parent_id" in data["child_columns"]["orders_items"]
    assert "execution_date" in data


def test_generate_run_report_empty_result(tmp_path):
    """Works with an empty result payload."""
    result = ExplodeResult(root_records=[], child_tables={})
    path = generate_run_report(
        source_name="empty",
        file_count=0,
        input_record_count=0,
        result=result,
        root_table="events",
        reports_dir=tmp_path,
    )
    data = json.loads(path.read_text(encoding="utf-8"))
    assert data["root_output_count"] == 0
    assert data["root_columns"] == []
    assert data["child_row_counts"] == {}


def test_generate_run_report_integration(data_dir):
    """End-to-end integration test up to report generation."""
    from src.config_loader import load_config
    from src.extract import extract_records
    from src.transform import transform
    from src.validate import validate_result

    import tempfile

    config = load_config("configs/ecommerce_orders.yaml")
    raw_dir = data_dir / "raw" / config.source_name
    file_count = len(list(raw_dir.glob("*.json")))
    records = extract_records(raw_dir)
    result = transform(records, config)
    with tempfile.TemporaryDirectory() as rej:
        v = validate_result(
            result,
            config.primary_key,
            config.source_name,
            rejected_dir=Path(rej),
        )

        with tempfile.TemporaryDirectory() as tmp:
            path = generate_run_report(
                source_name=config.source_name,
                file_count=file_count,
                input_record_count=len(records),
                result=v.valid,
                root_table=config.root_table,
                rejected_root_count=v.rejected_root_count,
                rejected_child_count=v.rejected_child_count,
                reports_dir=tmp,
            )
            data = json.loads(path.read_text(encoding="utf-8"))
            assert data["input_record_count"] == len(records)
            assert data["root_output_count"] == len(v.valid.root_records)
            assert data["rejected_root_count"] == v.rejected_root_count
            assert data["rejected_child_count"] == v.rejected_child_count
            assert "orders_items" in data["child_row_counts"]
