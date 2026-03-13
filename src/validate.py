"""Validate PK uniqueness and child parent links. Save rejected rows to disk."""

import json
import logging
from dataclasses import dataclass
from pathlib import Path
from typing import Any

from src.explode import ExplodeResult

logger = logging.getLogger(__name__)


@dataclass
class ValidateResult:
    """Validated payload plus rejection counters."""

    valid: ExplodeResult
    rejected_root_count: int
    rejected_child_count: int


def validate_result(
    result: ExplodeResult,
    primary_key: str,
    source_name: str,
    rejected_dir: str | Path = "data/rejected",
) -> ValidateResult:
    """Filter invalid rows and persist rejected payloads to `rejected.json`."""
    valid_root: list[dict[str, Any]] = []
    rejected_root: list[dict[str, Any]] = []
    seen_pk: set[Any] = set()

    for record in result.root_records:
        pk_val = record.get(primary_key)
        if pk_val is None:
            rejected_root.append(record)
            continue
        if pk_val in seen_pk:
            rejected_root.append(record)
            continue
        seen_pk.add(pk_val)
        valid_root.append(record)

    valid_children: dict[str, list[dict[str, Any]]] = {}
    rejected_children: dict[str, list[dict[str, Any]]] = {}
    total_rejected_children = 0

    valid_parent_ids = {record.get(primary_key) for record in valid_root}

    for table_name, rows in result.child_tables.items():
        valid: list[dict[str, Any]] = []
        rejected: list[dict[str, Any]] = list(result.rejected_child_tables.get(table_name, []))
        for row in rows:
            parent_id = row.get("parent_id")
            if parent_id is None:
                rejected.append(row)
            elif parent_id not in valid_parent_ids:
                rejected.append({**row, "_rejection_reason": "orphan_parent_id"})
            else:
                valid.append(row)
        valid_children[table_name] = valid
        rejected_children[table_name] = rejected
        total_rejected_children += len(rejected)

    if rejected_root or total_rejected_children > 0:
        _save_rejected(
            rejected_root=rejected_root,
            rejected_children=rejected_children,
            source_name=source_name,
            rejected_dir=Path(rejected_dir),
        )

    if result.root_records and len(rejected_root) == len(result.root_records):
        logger.warning(
            "All root records were rejected (input had %d)",
            len(result.root_records),
        )

    logger.info(
        "Validation: %d valid roots, %d rejected roots, %d rejected child rows",
        len(valid_root),
        len(rejected_root),
        total_rejected_children,
    )

    return ValidateResult(
        valid=ExplodeResult(root_records=valid_root, child_tables=valid_children),
        rejected_root_count=len(rejected_root),
        rejected_child_count=total_rejected_children,
    )


def _save_rejected(
    rejected_root: list[dict[str, Any]],
    rejected_children: dict[str, list[dict[str, Any]]],
    source_name: str,
    rejected_dir: Path,
) -> None:
    """Save rejected rows to `rejected.json`."""
    base = rejected_dir / source_name
    base.mkdir(parents=True, exist_ok=True)

    out: dict[str, Any] = {"root": rejected_root}
    for table, rows in rejected_children.items():
        if rows:
            out[table] = rows

    filepath = base / "rejected.json"
    with open(filepath, "w", encoding="utf-8") as f:
        json.dump(out, f, indent=2, ensure_ascii=False)

    logger.info("Rejected rows saved to %s", filepath)
