"""Run flatten then explode according to config."""

import logging
from typing import Any

from src.config_loader import PipelineConfig
from src.explode import ExplodeResult, explode_all_fields
from src.flatten import flatten_records

logger = logging.getLogger(__name__)


def transform(
    records: list[dict[str, Any]],
    config: PipelineConfig,
) -> ExplodeResult:
    """Apply flattening first, then explode configured arrays."""
    logger.info(
        "Transform started: %d records, flatten=%s, explode=%s",
        len(records),
        config.flatten_fields,
        config.explode_fields,
    )

    flattened = flatten_records(records, config.flatten_fields)
    result = explode_all_fields(
        flattened,
        config.explode_fields,
        config.primary_key,
        config.root_table,
    )

    logger.info(
        "Transform complete: %d root rows, %d child tables",
        len(result.root_records),
        len(result.child_tables),
    )
    return result
