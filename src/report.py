"""Run-level metrics report writer (`run_report_{source}.json`)."""

import json
import logging
from datetime import datetime, timezone
from pathlib import Path
from typing import Any

from src.explode import ExplodeResult

logger = logging.getLogger(__name__)


def generate_run_report(
    source_name: str,
    file_count: int,
    input_record_count: int,
    result: ExplodeResult,
    root_table: str,
    rejected_root_count: int = 0,
    rejected_child_count: int = 0,
    reports_dir: str | Path = "data/reports",
) -> Path:
    """Build and save run report with counts, columns, and timestamp."""
    root_count = len(result.root_records)
    child_row_counts: dict[str, int] = {
        table: len(rows) for table, rows in result.child_tables.items()
    }

    root_columns: list[str] = []
    if result.root_records:
        root_columns = list(result.root_records[0].keys())

    child_columns: dict[str, list[str]] = {}
    for table, rows in result.child_tables.items():
        if rows:
            child_columns[table] = list(rows[0].keys())

    report = {
        "source_name": source_name,
        "file_count": file_count,
        "input_record_count": input_record_count,
        "root_table": root_table,
        "root_output_count": root_count,
        "rejected_root_count": rejected_root_count,
        "rejected_child_count": rejected_child_count,
        "root_columns": root_columns,
        "child_row_counts": child_row_counts,
        "child_columns": child_columns,
        "execution_date": datetime.now(timezone.utc).isoformat(),
    }

    path = Path(reports_dir)
    path.mkdir(parents=True, exist_ok=True)
    filepath = path / f"run_report_{source_name}.json"

    with open(filepath, "w", encoding="utf-8") as f:
        json.dump(report, f, indent=2, ensure_ascii=False)

    logger.info("Run report saved: %s", filepath)
    return filepath
