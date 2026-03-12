"""Tests de transform."""

import pytest

from src.config_loader import load_config
from src.extract import extract_records
from src.transform import transform


def test_transform_ecommerce_orders(data_dir):
    """Pipeline completo: extract → transform con ecommerce_orders."""
    raw_dir = data_dir / "raw" / "ecommerce_orders"
    config = load_config("configs/ecommerce_orders.yaml")

    records = extract_records(raw_dir)
    assert len(records) > 0

    result = transform(records, config)

    assert len(result.root_records) == len(records)
    first = result.root_records[0]
    assert "customer" not in first
    assert "customer_id" in first or "customer_name" in first
    assert "items" not in first

    assert "orders_items" in result.child_tables
    child_rows = result.child_tables["orders_items"]
    assert len(child_rows) > 0
    assert "parent_id" in child_rows[0]
    assert "sku" in child_rows[0]


def test_transform_user_events_plain(data_dir):
    """user_events sin flatten ni explode: pasa igual."""
    raw_dir = data_dir / "raw" / "user_events"
    config = load_config("configs/user_events.yaml")

    records = extract_records(raw_dir)
    result = transform(records, config)

    assert len(result.root_records) == len(records)
    assert result.child_tables == {}
    assert "event_id" in result.root_records[0]
