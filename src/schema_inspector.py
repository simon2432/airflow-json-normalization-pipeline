"""Analiza registros y reporta campos, tipos y cuáles faltan en algunos registros."""

import json
import logging
from pathlib import Path
from typing import Any

logger = logging.getLogger(__name__)

_TYPE_MAP = {
    type(None): "null",
    bool: "bool",
    int: "int",
    float: "float",
    str: "str",
    dict: "dict",
    list: "list",
}


def _value_type(value: Any) -> str:
    return _TYPE_MAP.get(type(value), "unknown")


def inspect_schema(records: list[dict[str, Any]]) -> dict[str, Any]:
    """
    Recorre los registros y arma el schema: para cada campo, tipos vistos,
    present_count y missing_count. Listo para JSON.
    """
    if not records:
        return {"record_count": 0, "fields": {}}

    total = len(records)
    field_data: dict[str, dict[str, Any]] = {}

    for record in records:
        if not isinstance(record, dict):
            continue
        for key, value in record.items():
            if key not in field_data:
                field_data[key] = {"types": set(), "present_count": 0}
            field_data[key]["types"].add(_value_type(value))
            field_data[key]["present_count"] += 1

    for key, data in field_data.items():
        data["missing_count"] = total - data["present_count"]

    out_fields: dict[str, dict[str, Any]] = {}
    for key in sorted(field_data.keys()):
        data = field_data[key]
        out_fields[key] = {
            "types": sorted(data["types"]),
            "present_count": data["present_count"],
            "missing_count": data["missing_count"],
        }

    report = {
        "record_count": total,
        "fields": out_fields,
    }
    logger.info(
        "Schema inspeccionado: %d registros, %d campos",
        total,
        len(out_fields),
    )
    return report


def save_schema_report(
    report: dict[str, Any],
    source_name: str,
    reports_dir: str | Path = "data/reports",
) -> Path:
    """Guarda el report en reports_dir/schema_report_{source}.json. Crea el dir si falta."""
    path = Path(reports_dir)
    path.mkdir(parents=True, exist_ok=True)

    filename = f"schema_report_{source_name}.json"
    filepath = path / filename

    with open(filepath, "w", encoding="utf-8") as f:
        json.dump(report, f, indent=2, ensure_ascii=False)

    logger.info("Schema report guardado: %s", filepath)
    return filepath
