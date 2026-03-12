"""Tests de flatten."""

import pytest

from src.flatten import _flatten_dict, flatten_record, flatten_records


def test_flatten_dict_simple():
    """Dict simple se convierte en columnas con prefijo."""
    d = {"id": 1, "name": "Ana"}
    assert _flatten_dict(d, "customer") == {"customer_id": 1, "customer_name": "Ana"}


def test_flatten_record_one_nested():
    """Un campo anidado se aplana."""
    record = {"order_id": 1, "customer": {"id": 12, "name": "Ana"}}
    out = flatten_record(record, ("customer",))
    assert out == {"order_id": 1, "customer_id": 12, "customer_name": "Ana"}


def test_flatten_record_multiple_nested():
    """Varios campos anidados se aplanan."""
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
    """El registro original no se modifica."""
    record = {"id": 1, "nested": {"a": 1}}
    flatten_record(record, ("nested",))
    assert "nested" in record
    assert record["nested"] == {"a": 1}


def test_flatten_record_empty_flatten_fields():
    """Sin campos a flattenear, devuelve copia."""
    record = {"a": 1, "b": 2}
    out = flatten_record(record, ())
    assert out == {"a": 1, "b": 2}


def test_flatten_record_missing_field_ignored():
    """Campo no presente se ignora."""
    record = {"order_id": 1}
    out = flatten_record(record, ("customer",))
    assert out == {"order_id": 1}


def test_flatten_record_none_value_removed():
    """Si el campo es None, se elimina (no se agregan columnas)."""
    record = {"order_id": 1, "customer": None}
    out = flatten_record(record, ("customer",))
    assert out == {"order_id": 1}
    assert "customer" not in out


def test_flatten_record_list_value_removed():
    """Si el campo no es dict (ej. lista), se elimina."""
    record = {"order_id": 1, "items": [{"a": 1}]}
    out = flatten_record(record, ("items",))
    assert out == {"order_id": 1}


def test_flatten_records_batch():
    """Varios registros se procesan en lote."""
    records = [
        {"id": 1, "c": {"x": 1}},
        {"id": 2, "c": {"x": 2}},
    ]
    out = flatten_records(records, ("c",))
    assert len(out) == 2
    assert out[0] == {"id": 1, "c_x": 1}
    assert out[1] == {"id": 2, "c_x": 2}


def test_flatten_records_empty_fields_returns_copy():
    """flatten_fields vacío devuelve copias."""
    records = [{"a": 1}]
    out = flatten_records(records, ())
    assert out == [{"a": 1}]
