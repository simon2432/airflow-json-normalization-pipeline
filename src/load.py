"""Orchestrate SQLite loading while honoring output config flags."""

import logging
from pathlib import Path

from src.config_loader import PipelineConfig
from src.db import get_connection, load_result
from src.explode import ExplodeResult

logger = logging.getLogger(__name__)


def load_to_sqlite(
    result: ExplodeResult,
    config: PipelineConfig,
    db_path: str | Path = "sql/normalized.db",
) -> None:
    """Load root and child tables to SQLite when enabled."""
    if not config.output.load_to_sqlite:
        logger.info("load_to_sqlite disabled in config, skipping")
        return

    conn = get_connection(db_path)
    try:
        load_result(conn, result, root_table=config.root_table)
    finally:
        conn.close()
