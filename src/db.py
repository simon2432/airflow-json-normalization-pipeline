"""
Conexión a SQLite y carga de datos.

Crea tablas desde la estructura de los registros e inserta los datos.
DB en data/normalized.db.
"""

import logging
import sqlite3
from pathlib import Path
from typing import Any

from src.explode import ExplodeResult

logger = logging.getLogger(__name__)

DEFAULT_DB = Path("data/normalized.db")


def get_connection(db_path: str | Path = DEFAULT_DB) -> sqlite3.Connection:
    """Abre conexión a SQLite. Crea el archivo y directorio si no existen."""
    path = Path(db_path)
    path.parent.mkdir(parents=True, exist_ok=True)
    conn = sqlite3.connect(path)
    conn.row_factory = sqlite3.Row
    return conn


def _infer_type(values: list[Any]) -> str:
    """Infiere tipo SQLite desde valores: INTEGER, REAL o TEXT."""
    has_float = any(isinstance(v, float) for v in values if v is not None)
    if has_float:
        return "REAL"
    all_int = all(v is None or isinstance(v, (int, bool)) for v in values)
    if all_int:
        return "INTEGER"
    return "TEXT"


def _safe_ident(name: str) -> str:
    """Solo caracteres válidos para identificador SQL."""
    return "".join(c for c in name if c.isalnum() or c == "_") or "col"


def create_table_from_records(
    conn: sqlite3.Connection,
    table_name: str,
    records: list[dict[str, Any]],
    *,
    if_exists: str = "replace",
) -> None:
    """
    Crea tabla desde los registros. Infiere columnas y tipos.
    if_exists: 'replace' (DROP) o 'append' (solo INSERT, tabla debe existir).
    """
    if not records:
        return

    table = _safe_ident(table_name)
    if table != table_name:
        logger.warning("Nombre de tabla sanitizado: %s -> %s", table_name, table)

    keys = []
    seen = set()
    for r in records:
        for k in r:
            if k not in seen:
                keys.append(k)
                seen.add(k)

    cols = [_safe_ident(k) for k in keys]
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
    logger.info("Tabla %s creada con %d columnas", table, len(cols))


def insert_records(
    conn: sqlite3.Connection,
    table_name: str,
    records: list[dict[str, Any]],
) -> int:
    """Inserta registros en la tabla. La tabla debe existir. Devuelve cantidad insertada."""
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

    cols = [_safe_ident(k) for k in keys]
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
    Crea tablas y carga root_records + child_tables en SQLite.
    Usa replace: recrea las tablas en cada carga.
    """
    if result.root_records:
        create_table_from_records(conn, root_table, result.root_records, if_exists="replace")
        n = insert_records(conn, root_table, result.root_records)
        logger.info("Cargados %d registros en %s", n, root_table)

    for table_name, rows in result.child_tables.items():
        if rows:
            create_table_from_records(conn, table_name, rows, if_exists="replace")
            n = insert_records(conn, table_name, rows)
            logger.info("Cargados %d registros en %s", n, table_name)

    conn.commit()
