"""Tests for validate."""

import json
from pathlib import Path

import pytest

from src.explode import ExplodeResult
from src.validate import ValidateResult, validate_result


def test_validate_pk_null_rejected(tmp_path):
    """Root row with null PK is rejected."""
    result = ExplodeResult(
        root_records=[
            {"order_id": 1, "x": 1},
            {"order_id": None, "x": 2},
            {"order_id": 3, "x": 3},
        ],
        child_tables={},
    )
    v = validate_result(
        result,
        primary_key="order_id",
        source_name="test",
        rejected_dir=tmp_path,
    )
    assert len(v.valid.root_records) == 2
    assert v.rejected_root_count == 1
    assert v.valid.root_records[0]["order_id"] == 1
    assert v.valid.root_records[1]["order_id"] == 3


def test_validate_pk_duplicate_rejected(tmp_path):
    """Duplicate PK is rejected (first occurrence is kept)."""
    result = ExplodeResult(
        root_records=[
            {"order_id": 1, "x": 1},
            {"order_id": 1, "x": 2},
            {"order_id": 2, "x": 3},
        ],
        child_tables={},
    )
    v = validate_result(
        result,
        primary_key="order_id",
        source_name="test",
        rejected_dir=tmp_path,
    )
    assert len(v.valid.root_records) == 2
    assert v.rejected_root_count == 1
    assert v.valid.root_records[0]["order_id"] == 1
    assert v.valid.root_records[1]["order_id"] == 2


def test_validate_parent_id_null_rejected(tmp_path):
    """Child row with null parent_id is rejected."""
    result = ExplodeResult(
        root_records=[{"order_id": 1}],
        child_tables={
            "orders_items": [
                {"parent_id": 1, "sku": "A"},
                {"parent_id": None, "sku": "B"},
                {"parent_id": 1, "sku": "C"},
            ],
        },
    )
    v = validate_result(
        result,
        primary_key="order_id",
        source_name="test",
        rejected_dir=tmp_path,
    )
    assert len(v.valid.child_tables["orders_items"]) == 2
    assert v.rejected_child_count == 1


def test_validate_orphan_parent_id_rejected(tmp_path):
    """Child row with parent_id missing from valid roots is rejected."""
    result = ExplodeResult(
        root_records=[{"order_id": 1}],
        child_tables={
            "orders_items": [
                {"parent_id": 1, "sku": "A"},
                {"parent_id": 999, "sku": "B"},
            ],
        },
    )
    v = validate_result(
        result,
        primary_key="order_id",
        source_name="test",
        rejected_dir=tmp_path,
    )
    assert len(v.valid.child_tables["orders_items"]) == 1
    assert v.rejected_child_count == 1
    data = json.loads((tmp_path / "test" / "rejected.json").read_text(encoding="utf-8"))
    assert data["orders_items"][0]["_rejection_reason"] == "orphan_parent_id"


def test_validate_all_valid_no_rejected_file(tmp_path):
    """When all data is valid, rejected file is not created."""
    result = ExplodeResult(
        root_records=[{"order_id": 1}, {"order_id": 2}],
        child_tables={"orders_items": [{"parent_id": 1, "sku": "A"}]},
    )
    v = validate_result(
        result,
        primary_key="order_id",
        source_name="test",
        rejected_dir=tmp_path,
    )
    assert v.rejected_root_count == 0
    assert v.rejected_child_count == 0
    assert not (tmp_path / "test" / "rejected.json").exists()


def test_validate_saves_rejected(tmp_path):
    """Rejected rows are saved under rejected_dir/source/rejected.json."""
    result = ExplodeResult(
        root_records=[{"order_id": None, "x": 1}],
        child_tables={
            "orders_items": [{"parent_id": None, "sku": "X"}],
        },
        rejected_child_tables={
            "orders_items": [{"parent_id": 1, "sku": "Y", "_rejection_reason": "array_item_is_not_object"}],
        },
    )
    validate_result(
        result,
        primary_key="order_id",
        source_name="mysource",
        rejected_dir=tmp_path,
    )
    filepath = tmp_path / "mysource" / "rejected.json"
    assert filepath.exists()
    data = json.loads(filepath.read_text(encoding="utf-8"))
    assert len(data["root"]) == 1
    assert data["root"][0]["order_id"] is None
    assert len(data["orders_items"]) == 2
    assert any(row["parent_id"] is None for row in data["orders_items"])


def test_validate_integration(data_dir):
    """Integration run with real ecommerce data produces expected rejections."""
    from src.config_loader import load_config
    from src.extract import extract_records
    from src.transform import transform

    import tempfile

    config = load_config("configs/ecommerce_orders.yaml")
    records = extract_records(data_dir / "raw" / "ecommerce_orders")
    result = transform(records, config)

    with tempfile.TemporaryDirectory() as tmp:
        v = validate_result(
            result,
            primary_key=config.primary_key,
            source_name=config.source_name,
            rejected_dir=tmp,
        )
        # orders_2026_03_02 contains order_id: null and non-array items
        assert v.rejected_root_count >= 1
        assert len(v.valid.root_records) < len(result.root_records)
        assert (Path(tmp) / config.source_name / "rejected.json").exists()
