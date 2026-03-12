"""Lee JSONs de una carpeta y los normaliza a lista de registros."""

import json
import logging
from pathlib import Path

logger = logging.getLogger(__name__)


def _normalize_to_records(data: object) -> list[dict]:
    """Dict → [dict]. Lista → solo los elementos que son dict."""
    if isinstance(data, dict):
        return [data]
    if isinstance(data, list):
        return [item for item in data if isinstance(item, dict)]
    return []


def extract_records(raw_dir: str | Path, *, pattern: str = "*.json") -> list[dict]:
    """
    Lee los .json de raw_dir y devuelve una lista plana de registros.
    Acepta archivos con un solo dict o con lista de dicts.
    """
    path = Path(raw_dir)
    if not path.exists():
        logger.warning("Carpeta no existe: %s", path)
        return []

    files = sorted(path.glob(pattern))
    logger.info("Archivos encontrados: %d en %s", len(files), path)

    records: list[dict] = []
    files_read = 0

    for filepath in files:
        try:
            content = filepath.read_text(encoding="utf-8")
            data = json.loads(content)
            chunk = _normalize_to_records(data)
            records.extend(chunk)
            files_read += 1
        except json.JSONDecodeError as e:
            logger.error("Error parseando %s: %s", filepath.name, e)
        except OSError as e:
            logger.error("Error leyendo %s: %s", filepath.name, e)

    logger.info(
        "Lectura completa: %d archivos leídos, %d registros extraídos",
        files_read,
        len(records),
    )
    return records
