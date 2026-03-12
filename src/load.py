"""Orquesta la carga a SQLite. Usa db.load_result y respeta la config."""

import logging
from pathlib import Path

from src.config_loader import PipelineConfig
from src.db import get_connection, load_result
from src.explode import ExplodeResult

logger = logging.getLogger(__name__)


def load_to_sqlite(
    result: ExplodeResult,
    config: PipelineConfig,
    db_path: str | Path = "data/normalized.db",
) -> None:
    """Carga root y child en SQLite. Si load_to_sqlite=False, no hace nada."""
    if not config.output.load_to_sqlite:
        logger.info("load_to_sqlite deshabilitado en config, omitiendo")
        return

    conn = get_connection(db_path)
    try:
        load_result(conn, result, root_table=config.root_table)
    finally:
        conn.close()
