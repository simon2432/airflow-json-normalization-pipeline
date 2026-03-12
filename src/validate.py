"""Valida el resultado: PK no nula/única, parent_id en hijos. Rechazados a data/rejected/."""

import json
import logging
from dataclasses import dataclass
from pathlib import Path
from typing import Any

from src.explode import ExplodeResult

logger = logging.getLogger(__name__)


@dataclass
class ValidateResult:
    """Lo que pasa validación y cuántos se rechazaron."""

    valid: ExplodeResult
    rejected_root_count: int
    rejected_child_count: int


def validate_result(
    result: ExplodeResult,
    primary_key: str,
    source_name: str,
    rejected_dir: str | Path = "data/rejected",
) -> ValidateResult:
    """Filtra por PK y parent_id. Los que fallan van a rejected.json."""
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

    for table_name, rows in result.child_tables.items():
        valid: list[dict[str, Any]] = []
        rejected: list[dict[str, Any]] = []
        for row in rows:
            parent_id = row.get("parent_id")
            if parent_id is None:
                rejected.append(row)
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
            "Todos los registros root fueron rechazados (input tenía %d)",
            len(result.root_records),
        )

    logger.info(
        "Validación: %d root válidos, %d rechazados; %d child rechazados",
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
    """Guarda los rechazados en rejected.json."""
    base = rejected_dir / source_name
    base.mkdir(parents=True, exist_ok=True)

    out: dict[str, Any] = {"root": rejected_root}
    for table, rows in rejected_children.items():
        if rows:
            out[table] = rows

    filepath = base / "rejected.json"
    with open(filepath, "w", encoding="utf-8") as f:
        json.dump(out, f, indent=2, ensure_ascii=False)

    logger.info("Rechazados guardados en %s", filepath)
