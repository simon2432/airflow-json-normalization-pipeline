"""Tests for write_processed."""

import tempfile
from pathlib import Path

import pytest

from src.explode import ExplodeResult
from src.write_processed import write_processed_csv


def test_write_processed_creates_root_and_child_csv(tmp_path):
    """Writes root and child tables as CSV files under output_dir/source_name/."""
    result = ExplodeResult(
        root_records=[
            {"order_id": 1, "customer_id": 12},
            {"order_id": 2, "customer_id": 8},
        ],
        child_tables={
            "orders_items": [
                {"parent_id": 1, "sku": "A1", "qty": 2},
                {"parent_id": 2, "sku": "B2", "qty": 1},
            ],
        },
    )
    paths = write_processed_csv(
        result,
        root_table="orders",
        source_name="ecommerce_orders",
        output_dir=tmp_path,
    )
    assert len(paths) == 2
    assert (tmp_path / "ecommerce_orders" / "orders.csv").exists()
    assert (tmp_path / "ecommerce_orders" / "orders_items.csv").exists()

    orders_content = (tmp_path / "ecommerce_orders" / "orders.csv").read_text(encoding="utf-8")
    assert "order_id" in orders_content
    assert "1" in orders_content and "2" in orders_content

    items_content = (tmp_path / "ecommerce_orders" / "orders_items.csv").read_text(encoding="utf-8")
    assert "parent_id" in items_content
    assert "sku" in items_content


def test_write_processed_empty_child_tables(tmp_path):
    """If child_tables is empty, only root CSV is written."""
    result = ExplodeResult(
        root_records=[{"id": 1, "name": "a"}],
        child_tables={},
    )
    paths = write_processed_csv(
        result,
        root_table="events",
        source_name="events_sample",
        output_dir=tmp_path,
    )
    assert len(paths) == 1
    assert (tmp_path / "events_sample" / "events.csv").exists()


def test_write_processed_empty_child_list_skipped(tmp_path):
    """Child table with empty rows list does not create a file."""
    result = ExplodeResult(
        root_records=[{"order_id": 1}],
        child_tables={"orders_items": []},
    )
    paths = write_processed_csv(
        result,
        root_table="orders",
        source_name="test",
        output_dir=tmp_path,
    )
    assert len(paths) == 1
    assert (tmp_path / "test" / "orders.csv").exists()
    assert not (tmp_path / "test" / "orders_items.csv").exists()


def test_write_processed_integration(data_dir):
    """Extract + transform + write integration with real sample data."""
    from src.config_loader import load_config
    from src.extract import extract_records
    from src.transform import transform

    raw_dir = data_dir / "raw" / "ecommerce_orders"
    config = load_config("configs/ecommerce_orders.yaml")
    records = extract_records(raw_dir)
    result = transform(records, config)

    with tempfile.TemporaryDirectory() as tmp:
        paths = write_processed_csv(
            result,
            root_table=config.root_table,
            source_name=config.source_name,
            output_dir=tmp,
        )
        assert len(paths) >= 2
        assert any("orders.csv" in str(p) for p in paths)
        assert any("orders_items.csv" in str(p) for p in paths)
