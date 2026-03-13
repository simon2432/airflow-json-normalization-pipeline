"""
SQLite connection and data loading utilities.

Creates tables from record structures and inserts data into them.
Default DB path: sql/normalized.db.
"""

import logging
import sqlite3
from pathlib import Path
from typing import Any

from src.explode import ExplodeResult

logger = logging.getLogger(__name__)

DEFAULT_DB = Path("sql/normalized.db")


def get_connection(db_path: str | Path = DEFAULT_DB) -> sqlite3.Connection:
    """Open a SQLite connection and create parent directories if needed."""
    path = Path(db_path)
    path.parent.mkdir(parents=True, exist_ok=True)
    conn = sqlite3.connect(path)
    conn.row_factory = sqlite3.Row
    return conn


def _infer_type(values: list[Any]) -> str:
    """Infer SQLite type from a column sample: INTEGER, REAL, or TEXT."""
    has_float = any(isinstance(v, float) for v in values if v is not None)
    if has_float:
        return "REAL"
    all_int = all(v is None or isinstance(v, (int, bool)) for v in values)
    if all_int:
        return "INTEGER"
    return "TEXT"


def _safe_ident(name: str) -> str:
    """Keep only SQL-safe identifier characters."""
    return "".join(c for c in name if c.isalnum() or c == "_") or "col"


def _build_column_names(keys: list[str]) -> list[str]:
    """Generate unique SQL column names after sanitization."""
    used: set[str] = set()
    cols: list[str] = []
    for key in keys:
        base = _safe_ident(key)
        col = base
        suffix = 2
        while col in used:
            col = f"{base}_{suffix}"
            suffix += 1
        used.add(col)
        cols.append(col)
    return cols


def create_table_from_records(
    conn: sqlite3.Connection,
    table_name: str,
    records: list[dict[str, Any]],
    *,
    if_exists: str = "replace",
) -> None:
    """
    Create table from records, inferring columns and SQLite types.
    if_exists:
    - 'replace': recreate table
    - 'append': keep existing table (must already exist)
    """
    if not records:
        return
    if if_exists not in {"replace", "append"}:
        raise ValueError("if_exists must be 'replace' or 'append'")

    table = _safe_ident(table_name)
    if table != table_name:
        logger.warning("Table name sanitized: %s -> %s", table_name, table)

    keys = []
    seen = set()
    for r in records:
        for k in r:
            if k not in seen:
                keys.append(k)
                seen.add(k)

    cols = _build_column_names(keys)
    sample: dict[str, list[Any]] = {c: [] for c in cols}
    for r in records:
        for i, k in enumerate(keys):
            sample[cols[i]].append(r.get(k))

    col_defs = []
    for c in cols:
        t = _infer_type(sample[c])
        col_defs.append(f'"{c}" {t}')

    if if_exists == "replace":
        conn.execute(f'DROP TABLE IF EXISTS "{table}"')
        conn.execute(
            f'CREATE TABLE "{table}" ({", ".join(col_defs)})'
        )
        logger.info("Table %s created with %d columns", table, len(cols))
        return

    table_exists = conn.execute(
        "SELECT 1 FROM sqlite_master WHERE type='table' AND name = ?",
        (table,),
    ).fetchone()
    if table_exists is None:
        raise ValueError(
            f"Table '{table}' does not exist; if_exists='append' requires an existing table"
        )
    logger.info("Table %s exists, append mode enabled", table)


def insert_records(
    conn: sqlite3.Connection,
    table_name: str,
    records: list[dict[str, Any]],
) -> int:
    """Insert records into an existing table and return inserted row count."""
    if not records:
        return 0

    table = _safe_ident(table_name)
    keys = []
    seen = set()
    for r in records:
        for k in r:
            if k not in seen:
                keys.append(k)
                seen.add(k)

    cols = _build_column_names(keys)
    placeholders = ", ".join("?" for _ in cols)
    col_list = ", ".join(f'"{c}"' for c in cols)
    sql = f'INSERT INTO "{table}" ({col_list}) VALUES ({placeholders})'

    rows = []
    for r in records:
        row = [r.get(k) for k in keys]
        rows.append(row)

    conn.executemany(sql, rows)
    return len(rows)


def load_result(
    conn: sqlite3.Connection,
    result: ExplodeResult,
    root_table: str,
) -> None:
    """
    Create tables and load root_records + child_tables into SQLite.
    Uses replace mode to recreate tables on each run.
    """
    if result.root_records:
        create_table_from_records(conn, root_table, result.root_records, if_exists="replace")
        n = insert_records(conn, root_table, result.root_records)
        logger.info("Loaded %d records into %s", n, root_table)

    for table_name, rows in result.child_tables.items():
        if rows:
            create_table_from_records(conn, table_name, rows, if_exists="replace")
            n = insert_records(conn, table_name, rows)
            logger.info("Loaded %d records into %s", n, table_name)

    conn.commit()
