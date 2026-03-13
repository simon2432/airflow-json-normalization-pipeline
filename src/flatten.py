"""Flatten nested objects into flat columns (customer -> customer_id, customer_name)."""

import logging
from typing import Any

logger = logging.getLogger(__name__)


def _flatten_dict(inner: dict[str, Any], prefix: str) -> dict[str, Any]:
    """Prefix inner keys with the parent field name (id -> customer_id)."""
    out: dict[str, Any] = {}
    for key, value in inner.items():
        out[f"{prefix}_{key}"] = value
    return out


def flatten_record(
    record: dict[str, Any],
    flatten_fields: tuple[str, ...],
) -> dict[str, Any]:
    """Expand nested dict fields into flat columns without mutating input."""
    result: dict[str, Any] = dict(record)

    for field in flatten_fields:
        if field not in result:
            continue
        value = result.pop(field)
        if isinstance(value, dict):
            flat = _flatten_dict(value, field)
            result.update(flat)

    return result


def flatten_records(
    records: list[dict[str, Any]],
    flatten_fields: tuple[str, ...],
) -> list[dict[str, Any]]:
    """Apply flattening to all records."""
    if not flatten_fields:
        return [dict(r) for r in records]

    out = [flatten_record(r, flatten_fields) for r in records]
    logger.info("Flatten applied to %d records (%d fields)", len(out), len(flatten_fields))
    return out
