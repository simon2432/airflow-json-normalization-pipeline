"""Tests for flatten."""

import pytest

from src.flatten import _flatten_dict, flatten_record, flatten_records


def test_flatten_dict_simple():
    """A simple dict is flattened into prefixed columns."""
    d = {"id": 1, "name": "Ana"}
    assert _flatten_dict(d, "customer") == {"customer_id": 1, "customer_name": "Ana"}


def test_flatten_record_one_nested():
    """One nested field is flattened."""
    record = {"order_id": 1, "customer": {"id": 12, "name": "Ana"}}
    out = flatten_record(record, ("customer",))
    assert out == {"order_id": 1, "customer_id": 12, "customer_name": "Ana"}


def test_flatten_record_multiple_nested():
    """Multiple nested fields are flattened."""
    record = {
        "order_id": 1,
        "customer": {"id": 12, "name": "Ana"},
        "payment": {"method": "cc", "amount": 99.5},
    }
    out = flatten_record(record, ("customer", "payment"))
    assert out["order_id"] == 1
    assert out["customer_id"] == 12
    assert out["customer_name"] == "Ana"
    assert out["payment_method"] == "cc"
    assert out["payment_amount"] == 99.5


def test_flatten_record_original_unchanged():
    """Original record is not mutated."""
    record = {"id": 1, "nested": {"a": 1}}
    flatten_record(record, ("nested",))
    assert "nested" in record
    assert record["nested"] == {"a": 1}


def test_flatten_record_empty_flatten_fields():
    """No flatten fields returns a copy."""
    record = {"a": 1, "b": 2}
    out = flatten_record(record, ())
    assert out == {"a": 1, "b": 2}


def test_flatten_record_missing_field_ignored():
    """Missing flatten field is ignored."""
    record = {"order_id": 1}
    out = flatten_record(record, ("customer",))
    assert out == {"order_id": 1}


def test_flatten_record_none_value_removed():
    """None nested value is removed and does not generate columns."""
    record = {"order_id": 1, "customer": None}
    out = flatten_record(record, ("customer",))
    assert out == {"order_id": 1}
    assert "customer" not in out


def test_flatten_record_list_value_removed():
    """Non-dict nested values (e.g. list) are removed."""
    record = {"order_id": 1, "items": [{"a": 1}]}
    out = flatten_record(record, ("items",))
    assert out == {"order_id": 1}


def test_flatten_records_batch():
    """Batch flatten works for multiple records."""
    records = [
        {"id": 1, "c": {"x": 1}},
        {"id": 2, "c": {"x": 2}},
    ]
    out = flatten_records(records, ("c",))
    assert len(out) == 2
    assert out[0] == {"id": 1, "c_x": 1}
    assert out[1] == {"id": 2, "c_x": 2}


def test_flatten_records_empty_fields_returns_copy():
    """Empty flatten_fields returns copied records."""
    records = [{"a": 1}]
    out = flatten_records(records, ())
    assert out == [{"a": 1}]
