#!/usr/bin/env python3
"""Genera el schema report para una fuente. Uso: python scripts/generate_schema_report.py [source]."""

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from src.extract import extract_records
from src.schema_inspector import inspect_schema, save_schema_report

_BASE = Path(__file__).resolve().parent.parent


def main(base_dir: Path | None = None, source: str | None = None) -> int:
    """Extrae JSON, inspecciona schema y guarda report. Devuelve 0 si ok, 1 si error."""
    base = base_dir or _BASE
    source = source or (sys.argv[1] if len(sys.argv) > 1 else "ecommerce_orders")
    raw_dir = base / "data" / "raw" / source
    if not raw_dir.exists():
        print(f"Error: {raw_dir} no existe")
        return 1
    records = extract_records(raw_dir)
    report = inspect_schema(records)
    path = save_schema_report(report, source, reports_dir=base / "data" / "reports")
    print(f"Schema report guardado: {path}")
    print(f"  {report['record_count']} registros, {len(report['fields'])} campos")
    return 0


if __name__ == "__main__":
    sys.exit(main())
