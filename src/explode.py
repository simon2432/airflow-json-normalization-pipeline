"""Arrays → filas en tablas hijas, cada una con parent_id. Tabla = {root}_{campo}."""

import logging
from dataclasses import dataclass
from typing import Any

logger = logging.getLogger(__name__)


@dataclass
class ExplodeResult:
    """Raíz sin los arrays + dict de tablas hijas con sus filas."""

    root_records: list[dict[str, Any]]
    child_tables: dict[str, list[dict[str, Any]]]


def explode_field(
    records: list[dict[str, Any]],
    field_name: str,
    primary_key: str,
    child_table_name: str,
) -> ExplodeResult:
    """Explota un solo array: una fila por elemento, con parent_id. Omite elementos no-dict."""
    root_records: list[dict[str, Any]] = []
    child_rows: list[dict[str, Any]] = []

    for record in records:
        root_copy = dict(record)
        root_copy.pop(field_name, None)
        parent_id = root_copy.get(primary_key)
        root_records.append(root_copy)

        if parent_id is not None:
            value = record.get(field_name)
            if isinstance(value, list):
                for item in value:
                    if isinstance(item, dict):
                        child_rows.append({"parent_id": parent_id, **item})

    logger.debug(
        "Explode campo %s: %d registros raíz, %d filas en %s",
        field_name,
        len(root_records),
        len(child_rows),
        child_table_name,
    )
    return ExplodeResult(
        root_records=root_records,
        child_tables={child_table_name: child_rows},
    )


def explode_all_fields(
    records: list[dict[str, Any]],
    explode_fields: tuple[str, ...],
    primary_key: str,
    root_table: str,
) -> ExplodeResult:
    """Explota varios arrays. Cada tabla hija se llama {root_table}_{campo}."""
    if not explode_fields:
        return ExplodeResult(
            root_records=[dict(r) for r in records],
            child_tables={},
        )

    current_records = list(records)
    all_child_tables: dict[str, list[dict[str, Any]]] = {}

    for field in explode_fields:
        child_table_name = f"{root_table}_{field}"
        result = explode_field(
            current_records,
            field,
            primary_key,
            child_table_name,
        )
        current_records = result.root_records
        all_child_tables.update(result.child_tables)

    total_children = sum(len(rows) for rows in all_child_tables.values())
    logger.info(
        "Explode aplicado: %d registros raíz, %d filas en tablas hijas",
        len(current_records),
        total_children,
    )
    return ExplodeResult(
        root_records=current_records,
        child_tables=all_child_tables,
    )
