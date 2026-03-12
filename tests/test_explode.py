"""Tests de explode."""

import pytest

from src.explode import ExplodeResult, explode_all_fields, explode_field


def test_explode_field_single_array():
    """Explota un array en filas con parent_id."""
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
    """Array vacío no genera filas hijas."""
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


def test_explode_field_missing_field():
    """Campo no presente se elimina del root."""
    records = [{"order_id": 1}]
    result = explode_field(
        records,
        field_name="items",
        primary_key="order_id",
        child_table_name="orders_items",
    )
    assert result.root_records == [{"order_id": 1}]
    assert result.child_tables["orders_items"] == []


def test_explode_field_skips_non_dict_elements():
    """Elementos del array que no son dict se omiten."""
    records = [{"order_id": 1, "items": [{"sku": "A"}, 42, "x"]}]
    result = explode_field(
        records,
        field_name="items",
        primary_key="order_id",
        child_table_name="orders_items",
    )
    assert len(result.child_tables["orders_items"]) == 1
    assert result.child_tables["orders_items"][0] == {"parent_id": 1, "sku": "A"}


def test_explode_all_fields_single():
    """Un campo: mismo comportamiento que explode_field."""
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
    """Sin explode_fields, devuelve copias sin child_tables."""
    records = [{"id": 1, "x": 2}]
    result = explode_all_fields(
        records,
        explode_fields=(),
        primary_key="id",
        root_table="t",
    )
    assert result.root_records == [{"id": 1, "x": 2}]
    assert result.child_tables == {}


def test_explode_all_fields_non_list_ignored():
    """Campo que no es lista se elimina del root, no genera filas."""
    records = [{"order_id": 1, "items": "not_a_list"}]
    result = explode_all_fields(
        records,
        explode_fields=("items",),
        primary_key="order_id",
        root_table="orders",
    )
    assert "items" not in result.root_records[0]
    assert result.child_tables["orders_items"] == []


def test_explode_all_fields_multiple():
    """Varios explode_fields generan varias tablas hijas."""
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
