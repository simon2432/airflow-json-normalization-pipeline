"""Tests for db."""

from pathlib import Path

import pytest

from src.db import (
    create_table_from_records,
    get_connection,
    insert_records,
    load_result,
)
from src.explode import ExplodeResult


def test_get_connection_creates_db(tmp_path):
    """Connection helper creates DB file and parent directory if missing."""
    db = tmp_path / "nested" / "data.db"
    conn = get_connection(db)
    conn.execute("SELECT 1")
    conn.close()
    assert db.exists()


def test_create_table_from_records(tmp_path):
    """Create table from inferred columns and insert rows."""
    conn = get_connection(tmp_path / "test.db")
    records = [
        {"id": 1, "name": "a"},
        {"id": 2, "name": "b"},
    ]
    create_table_from_records(conn, "users", records)
    insert_records(conn, "users", records)
    conn.commit()

    rows = conn.execute("SELECT * FROM users ORDER BY id").fetchall()
    assert len(rows) == 2
    assert rows[0]["id"] == 1
    assert rows[0]["name"] == "a"
    conn.close()


def test_insert_records_empty_returns_zero(tmp_path):
    """insert_records returns 0 for empty input."""
    conn = get_connection(tmp_path / "test.db")
    conn.execute("CREATE TABLE t (id INTEGER)")
    n = insert_records(conn, "t", [])
    assert n == 0
    conn.close()


def test_load_result_root_and_children(tmp_path):
    """load_result creates and fills root and child tables."""
    conn = get_connection(tmp_path / "test.db")
    result = ExplodeResult(
        root_records=[
            {"order_id": 1, "total": 99.5},
            {"order_id": 2, "total": 50.0},
        ],
        child_tables={
            "orders_items": [
                {"parent_id": 1, "sku": "A1", "qty": 2},
                {"parent_id": 2, "sku": "B2", "qty": 1},
            ],
        },
    )
    load_result(conn, result, root_table="orders")
    conn.close()

    conn2 = get_connection(tmp_path / "test.db")
    root = conn2.execute("SELECT * FROM orders ORDER BY order_id").fetchall()
    assert len(root) == 2
    assert root[0]["order_id"] == 1
    assert root[0]["total"] == 99.5

    child = conn2.execute("SELECT * FROM orders_items ORDER BY parent_id").fetchall()
    assert len(child) == 2
    assert child[0]["parent_id"] == 1
    assert child[0]["sku"] == "A1"
    conn2.close()


def test_load_result_empty_child_skipped(tmp_path):
    """Child table with empty rows does not create a table."""
    conn = get_connection(tmp_path / "test.db")
    result = ExplodeResult(
        root_records=[{"id": 1}],
        child_tables={"items": []},
    )
    load_result(conn, result, root_table="events")
    conn.close()

    conn2 = get_connection(tmp_path / "test.db")
    tables = conn2.execute(
        "SELECT name FROM sqlite_master WHERE type='table'"
    ).fetchall()
    names = [r[0] for r in tables]
    assert "events" in names
    assert "items" not in names
    conn2.close()


def test_create_table_append_requires_existing_table(tmp_path):
    """append mode fails if the destination table does not exist."""
    conn = get_connection(tmp_path / "append.db")
    with pytest.raises(ValueError):
        create_table_from_records(
            conn,
            "orders",
            [{"order_id": 1, "total": 10}],
            if_exists="append",
        )
    conn.close()


def test_create_table_sanitized_column_collisions(tmp_path):
    """Sanitized column name collisions are made unique."""
    conn = get_connection(tmp_path / "collision.db")
    records = [{"a-b": 1, "ab": 2}]
    create_table_from_records(conn, "t", records, if_exists="replace")
    insert_records(conn, "t", records)
    conn.commit()
    cols = conn.execute('PRAGMA table_info("t")').fetchall()
    names = [c["name"] for c in cols]
    assert names == ["ab", "ab_2"]
    conn.close()


def test_load_result_integration(data_dir):
    """Extract -> transform -> validate -> load integration test."""
    from src.config_loader import load_config
    from src.extract import extract_records
    from src.transform import transform
    from src.validate import validate_result

    import tempfile

    config = load_config("configs/ecommerce_orders.yaml")
    records = extract_records(data_dir / "raw" / "ecommerce_orders")
    result = transform(records, config)
    with tempfile.TemporaryDirectory() as tmp:
        v = validate_result(
            result,
            config.primary_key,
            config.source_name,
            rejected_dir=Path(tmp) / "rejected",
        )
        db_path = Path(tmp) / "normalized.db"
        conn = get_connection(db_path)
        load_result(conn, v.valid, root_table=config.root_table)
        conn.close()

        conn2 = get_connection(db_path)
        count = conn2.execute("SELECT COUNT(*) FROM orders").fetchone()[0]
        assert count > 0
        count_items = conn2.execute("SELECT COUNT(*) FROM orders_items").fetchone()[0]
        assert count_items > 0
        conn2.close()
