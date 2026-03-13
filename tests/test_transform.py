"""Tests for transform."""

import pytest

from src.config_loader import load_config
from src.extract import extract_records
from src.transform import transform


def test_transform_ecommerce_orders(data_dir):
    """End-to-end transform on ecommerce_orders sample."""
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


def test_transform_without_flatten_or_explode():
    """Transform keeps records unchanged when no flatten/explode fields are configured."""
    from src.config_loader import PipelineConfig, OutputConfig

    config = PipelineConfig(
        source_name="events",
        root_table="events",
        primary_key="event_id",
        flatten_fields=(),
        explode_fields=(),
        output=OutputConfig(),
    )
    records = [{"event_id": "e1", "kind": "click"}]
    result = transform(records, config)

    assert result.root_records == records
    assert result.child_tables == {}
