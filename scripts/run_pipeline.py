#!/usr/bin/env python3
"""
Run the full pipeline: raw JSON -> normalized outputs.
Usage: python scripts/run_pipeline.py [config.yaml]
Default: configs/ecommerce_orders.yaml
"""
import sys
from pathlib import Path

project = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(project))

from src.config_loader import load_config
from src.extract import extract_records
from src.schema_inspector import inspect_schema, save_schema_report
from src.transform import transform
from src.validate import validate_result
from src.load import load_to_sqlite
from src.write_processed import write_processed_csv
from src.report import generate_run_report


def main(config_path: str = "configs/ecommerce_orders.yaml") -> int:
    raw_dir = project / "data" / "raw"
    reports_dir = project / "data" / "reports"
    processed_dir = project / "data" / "processed"
    rejected_dir = project / "data" / "rejected"
    db_path = project / "sql" / "normalized.db"

    config = load_config(project / config_path)
    source_raw = raw_dir / config.source_name

    print(f"> Extraction: {source_raw}")
    records = extract_records(source_raw)
    file_count = len(list(source_raw.glob("*.json")))
    print(f"  {file_count} files, {len(records)} records")

    print("> Schema inspection")
    schema_report = inspect_schema(records)
    save_schema_report(schema_report, config.source_name, reports_dir=reports_dir)

    print("> Transformation (flatten + explode)")
    result = transform(records, config)

    print("> Validation")
    validated = validate_result(
        result, config.primary_key, config.source_name, rejected_dir=rejected_dir
    )

    if config.output.write_processed_csv:
        print("> Writing CSV files")
        write_processed_csv(
            validated.valid, config.root_table, config.source_name, output_dir=processed_dir
        )

    if config.output.load_to_sqlite:
        print("> Loading SQLite")
        load_to_sqlite(validated.valid, config, db_path=db_path)
        print(f"  DB: {db_path}")

    print("> Run report")
    generate_run_report(
        config.source_name, file_count, len(records),
        validated.valid,
        config.root_table,
        rejected_root_count=validated.rejected_root_count,
        rejected_child_count=validated.rejected_child_count,
        reports_dir=reports_dir,
    )
    print("OK: Pipeline completed")
    return 0


if __name__ == "__main__":
    config = sys.argv[1] if len(sys.argv) > 1 else "configs/ecommerce_orders.yaml"
    sys.exit(main(config))
