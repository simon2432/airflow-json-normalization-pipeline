"""Tests for load."""

from pathlib import Path

import pytest

from src.config_loader import PipelineConfig, OutputConfig
from src.explode import ExplodeResult
from src.load import load_to_sqlite


def test_load_to_sqlite_when_enabled(tmp_path):
    """Loads root and child tables when load_to_sqlite=True."""
    config = PipelineConfig(
        source_name="test",
        root_table="orders",
        primary_key="order_id",
        flatten_fields=(),
        explode_fields=("items",),
        output=OutputConfig(write_processed_csv=False, load_to_sqlite=True),
    )
    result = ExplodeResult(
        root_records=[{"order_id": 1, "total": 99}, {"order_id": 2, "total": 50}],
        child_tables={"orders_items": [{"parent_id": 1, "sku": "A"}]},
    )
    load_to_sqlite(result, config, db_path=tmp_path / "test.db")

    import sqlite3
    conn = sqlite3.connect(tmp_path / "test.db")
    root = conn.execute("SELECT * FROM orders").fetchall()
    assert len(root) == 2
    child = conn.execute("SELECT * FROM orders_items").fetchall()
    assert len(child) == 1
    conn.close()


def test_load_to_sqlite_when_disabled(tmp_path):
    """Skips loading when load_to_sqlite=False."""
    config = PipelineConfig(
        source_name="test",
        root_table="orders",
        primary_key="order_id",
        flatten_fields=(),
        explode_fields=(),
        output=OutputConfig(write_processed_csv=True, load_to_sqlite=False),
    )
    result = ExplodeResult(
        root_records=[{"order_id": 1}],
        child_tables={},
    )
    load_to_sqlite(result, config, db_path=tmp_path / "test.db")

    assert not (tmp_path / "test.db").exists()


def test_load_to_sqlite_idempotent(tmp_path):
    """Second run replaces tables in replace mode."""
    config = PipelineConfig(
        source_name="test",
        root_table="orders",
        primary_key="order_id",
        flatten_fields=(),
        explode_fields=(),
        output=OutputConfig(load_to_sqlite=True),
    )
    result1 = ExplodeResult(
        root_records=[{"order_id": 1}, {"order_id": 2}],
        child_tables={},
    )
    load_to_sqlite(result1, config, db_path=tmp_path / "test.db")

    result2 = ExplodeResult(
        root_records=[{"order_id": 10}],
        child_tables={},
    )
    load_to_sqlite(result2, config, db_path=tmp_path / "test.db")

    import sqlite3
    conn = sqlite3.connect(tmp_path / "test.db")
    rows = conn.execute("SELECT * FROM orders").fetchall()
    assert len(rows) == 1
    assert rows[0][0] == 10
    conn.close()


def test_load_integration(data_dir):
    """End-to-end integration test up to DB load."""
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
        load_to_sqlite(v.valid, config, db_path=db_path)

        import sqlite3
        conn = sqlite3.connect(db_path)
        count = conn.execute("SELECT COUNT(*) FROM orders").fetchone()[0]
        assert count > 0
        conn.close()
