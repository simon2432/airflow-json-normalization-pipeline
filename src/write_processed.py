"""Write root and child tables to CSV files (data/processed/)."""

import csv
import logging
from pathlib import Path
from typing import Any

from src.explode import ExplodeResult

logger = logging.getLogger(__name__)


def write_processed_csv(
    result: ExplodeResult,
    root_table: str,
    source_name: str,
    output_dir: str | Path = "data/processed",
) -> list[Path]:
    """Write root and child tables as CSV under output_dir/source_name/."""
    base = Path(output_dir) / source_name
    base.mkdir(parents=True, exist_ok=True)
    written: list[Path] = []

    if result.root_records:
        path = base / f"{root_table}.csv"
        _write_csv(path, result.root_records)
        written.append(path)

    for table_name, rows in result.child_tables.items():
        if rows:
            path = base / f"{table_name}.csv"
            _write_csv(path, rows)
            written.append(path)

    logger.info("CSV files written: %s", [str(p) for p in written])
    return written


def _write_csv(filepath: Path, rows: list[dict[str, Any]]) -> None:
    """Write dictionaries to CSV using the first row keys as base headers."""
    if not rows:
        return
    fieldnames = list(rows[0].keys())
    for row in rows[1:]:
        for k in row:
            if k not in fieldnames:
                fieldnames.append(k)

    with open(filepath, "w", newline="", encoding="utf-8") as f:
        writer = csv.DictWriter(f, fieldnames=fieldnames, extrasaction="ignore")
        writer.writeheader()
        writer.writerows(rows)
