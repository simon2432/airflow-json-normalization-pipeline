"""Explode array fields into child tables with one row per item."""

import logging
from dataclasses import dataclass, field
from typing import Any

logger = logging.getLogger(__name__)


@dataclass
class ExplodeResult:
    """Root rows plus generated child tables and rejected child rows."""

    root_records: list[dict[str, Any]]
    child_tables: dict[str, list[dict[str, Any]]]
    rejected_child_tables: dict[str, list[dict[str, Any]]] = field(default_factory=dict)


def explode_field(
    records: list[dict[str, Any]],
    field_name: str,
    primary_key: str,
    child_table_name: str,
) -> ExplodeResult:
    """Explode one array field and keep traceable rejected child rows."""
    root_records: list[dict[str, Any]] = []
    child_rows: list[dict[str, Any]] = []
    rejected_rows: list[dict[str, Any]] = []

    for record in records:
        root_copy = dict(record)
        root_copy.pop(field_name, None)
        parent_id = root_copy.get(primary_key)
        root_records.append(root_copy)
        value = record.get(field_name)

        if value is None:
            continue

        if not isinstance(value, list):
            rejected_rows.append(
                {
                    "parent_id": parent_id,
                    "_source_field": field_name,
                    "_rejection_reason": "field_is_not_array",
                    "_raw_value": value,
                }
            )
            continue

        for item in value:
            if not isinstance(item, dict):
                rejected_rows.append(
                    {
                        "parent_id": parent_id,
                        "_source_field": field_name,
                        "_rejection_reason": "array_item_is_not_object",
                        "_raw_item": item,
                    }
                )
                continue

            row = {"parent_id": parent_id, **item}
            if parent_id is None:
                row["_source_field"] = field_name
                row["_rejection_reason"] = "missing_parent_id"
                rejected_rows.append(row)
            else:
                child_rows.append(row)

    logger.debug(
        "Explode field %s: %d root rows, %d valid rows in %s, %d rejected rows",
        field_name,
        len(root_records),
        len(child_rows),
        child_table_name,
        len(rejected_rows),
    )
    return ExplodeResult(
        root_records=root_records,
        child_tables={child_table_name: child_rows},
        rejected_child_tables={child_table_name: rejected_rows},
    )


def explode_all_fields(
    records: list[dict[str, Any]],
    explode_fields: tuple[str, ...],
    primary_key: str,
    root_table: str,
) -> ExplodeResult:
    """Explode all configured array fields into `{root_table}_{field}` child tables."""
    if not explode_fields:
        return ExplodeResult(
            root_records=[dict(r) for r in records],
            child_tables={},
            rejected_child_tables={},
        )

    current_records = list(records)
    all_child_tables: dict[str, list[dict[str, Any]]] = {}
    all_rejected_child_tables: dict[str, list[dict[str, Any]]] = {}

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
        all_rejected_child_tables.update(result.rejected_child_tables)

    total_children = sum(len(rows) for rows in all_child_tables.values())
    total_rejected = sum(len(rows) for rows in all_rejected_child_tables.values())
    logger.info(
        "Explode applied: %d root rows, %d valid child rows, %d rejected child rows",
        len(current_records),
        total_children,
        total_rejected,
    )
    return ExplodeResult(
        root_records=current_records,
        child_tables=all_child_tables,
        rejected_child_tables=all_rejected_child_tables,
    )
