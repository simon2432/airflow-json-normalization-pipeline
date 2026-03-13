"""Tests for explode."""

import pytest

from src.explode import ExplodeResult, explode_all_fields, explode_field


def test_explode_field_single_array():
    """Explodes an array field into child rows with parent_id."""
    records = [
        {"order_id": 1, "items": [{"sku": "A1", "qty": 2}, {"sku": "B2", "qty": 1}]},
        {"order_id": 2, "items": [{"sku": "C3", "qty": 3}]},
    ]
    result = explode_field(
        records,
        field_name="items",
        primary_key="order_id",
        child_table_name="orders_items",
    )
    assert len(result.root_records) == 2
    assert "items" not in result.root_records[0]
    assert result.root_records[0]["order_id"] == 1

    assert "orders_items" in result.child_tables
    rows = result.child_tables["orders_items"]
    assert len(rows) == 3
    assert rows[0] == {"parent_id": 1, "sku": "A1", "qty": 2}
    assert rows[1] == {"parent_id": 1, "sku": "B2", "qty": 1}
    assert rows[2] == {"parent_id": 2, "sku": "C3", "qty": 3}


def test_explode_field_empty_array():
    """Empty array does not produce child rows."""
    records = [{"order_id": 1, "items": []}]
    result = explode_field(
        records,
        field_name="items",
        primary_key="order_id",
        child_table_name="orders_items",
    )
    assert len(result.root_records) == 1
    assert "items" not in result.root_records[0]
    assert result.child_tables["orders_items"] == []
    assert result.rejected_child_tables["orders_items"] == []


def test_explode_field_missing_field():
    """Missing explode field is removed from root copy without child rows."""
    records = [{"order_id": 1}]
    result = explode_field(
        records,
        field_name="items",
        primary_key="order_id",
        child_table_name="orders_items",
    )
    assert result.root_records == [{"order_id": 1}]
    assert result.child_tables["orders_items"] == []
    assert result.rejected_child_tables["orders_items"] == []


def test_explode_field_skips_non_dict_elements():
    """Non-dict array items are tracked as rejected child rows."""
    records = [{"order_id": 1, "items": [{"sku": "A"}, 42, "x"]}]
    result = explode_field(
        records,
        field_name="items",
        primary_key="order_id",
        child_table_name="orders_items",
    )
    assert len(result.child_tables["orders_items"]) == 1
    assert result.child_tables["orders_items"][0] == {"parent_id": 1, "sku": "A"}
    assert len(result.rejected_child_tables["orders_items"]) == 2
    assert result.rejected_child_tables["orders_items"][0]["_rejection_reason"] == "array_item_is_not_object"


def test_explode_all_fields_single():
    """Single explode field behaves like explode_field."""
    records = [
        {"order_id": 1, "items": [{"sku": "A1", "qty": 2}]},
        {"order_id": 2, "items": [{"sku": "B2", "qty": 1}]},
    ]
    result = explode_all_fields(
        records,
        explode_fields=("items",),
        primary_key="order_id",
        root_table="orders",
    )
    assert len(result.root_records) == 2
    assert "orders_items" in result.child_tables
    assert result.child_tables["orders_items"][0] == {"parent_id": 1, "sku": "A1", "qty": 2}


def test_explode_all_fields_empty():
    """Without explode_fields, returns root copies and no child tables."""
    records = [{"id": 1, "x": 2}]
    result = explode_all_fields(
        records,
        explode_fields=(),
        primary_key="id",
        root_table="t",
    )
    assert result.root_records == [{"id": 1, "x": 2}]
    assert result.child_tables == {}
    assert result.rejected_child_tables == {}


def test_explode_all_fields_non_list_ignored():
    """Non-list explode field value is tracked as rejected."""
    records = [{"order_id": 1, "items": "not_a_list"}]
    result = explode_all_fields(
        records,
        explode_fields=("items",),
        primary_key="order_id",
        root_table="orders",
    )
    assert "items" not in result.root_records[0]
    assert result.child_tables["orders_items"] == []
    assert len(result.rejected_child_tables["orders_items"]) == 1
    assert result.rejected_child_tables["orders_items"][0]["_rejection_reason"] == "field_is_not_array"


def test_explode_all_fields_multiple():
    """Multiple explode_fields create multiple child tables."""
    records = [
        {
            "id": 1,
            "tags": [{"name": "a"}, {"name": "b"}],
            "links": [{"url": "x"}],
        },
    ]
    result = explode_all_fields(
        records,
        explode_fields=("tags", "links"),
        primary_key="id",
        root_table="doc",
    )
    assert "tags" not in result.root_records[0]
    assert "links" not in result.root_records[0]
    assert len(result.child_tables["doc_tags"]) == 2
    assert len(result.child_tables["doc_links"]) == 1
    assert result.child_tables["doc_links"][0] == {"parent_id": 1, "url": "x"}


def test_explode_field_missing_parent_rejected():
    """Missing parent PK should reject child rows instead of dropping them."""
    records = [{"items": [{"sku": "A1"}]}]
    result = explode_field(
        records,
        field_name="items",
        primary_key="order_id",
        child_table_name="orders_items",
    )
    assert result.child_tables["orders_items"] == []
    assert len(result.rejected_child_tables["orders_items"]) == 1
    assert result.rejected_child_tables["orders_items"][0]["_rejection_reason"] == "missing_parent_id"
