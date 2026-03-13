"""Read JSON files from a folder and normalize them into records."""

import json
import logging
from pathlib import Path

logger = logging.getLogger(__name__)


def _normalize_to_records(data: object) -> list[dict]:
    """Wrap a dict in a list, or filter dicts when input is a list."""
    if isinstance(data, dict):
        return [data]
    if isinstance(data, list):
        return [item for item in data if isinstance(item, dict)]
    return []


def extract_records(raw_dir: str | Path, *, pattern: str = "*.json") -> list[dict]:
    """Read all JSON files in a directory and return a flat list of records."""
    path = Path(raw_dir)
    if not path.exists():
        logger.warning("Directory does not exist: %s", path)
        return []

    files = sorted(path.glob(pattern))
    logger.info("Files found: %d in %s", len(files), path)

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
            logger.error("Failed to parse %s: %s", filepath.name, e)
        except OSError as e:
            logger.error("Failed to read %s: %s", filepath.name, e)

    logger.info(
        "Read complete: %d files processed, %d records extracted",
        files_read,
        len(records),
    )
    return records
