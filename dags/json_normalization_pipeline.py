"""
Airflow DAG that orchestrates the JSON normalization pipeline.

Flow: load_config -> extract -> inspect_schema -> flatten -> explode
      -> validate -> load_structured_tables -> generate_run_report
"""

import logging
from datetime import datetime, timedelta, timezone
from pathlib import Path

from airflow.decorators import dag, task
from airflow.models import Variable

_PROJECT = Path(__file__).resolve().parent.parent
_DEFAULT_CONFIG = _PROJECT / "configs" / "ecommerce_orders.yaml"

logger = logging.getLogger(__name__)


def _get_config_path() -> str:
    """Read config path from Airflow Variable with default fallback."""
    try:
        return str(_PROJECT / Variable.get("json_normalization_config", default_var="configs/ecommerce_orders.yaml"))
    except Exception:
        return str(_DEFAULT_CONFIG)


@dag(
    dag_id="json_normalization_pipeline",
    schedule=None,
    start_date=datetime(2024, 1, 1, tzinfo=timezone.utc),
    catchup=False,
    tags=["json", "normalization", "etl"],
    default_args={
        "retries": 2,
        "retry_delay": timedelta(minutes=1),
        "owner": "airflow",
    },
)
def json_normalization_pipeline():
    """Pipeline: raw JSON -> normalized tables -> SQLite + reports."""

    @task
    def load_config(config_path: str) -> dict:
        from src.config_loader import load_config as _load_config

        logger.info("Loading config: %s", config_path)
        config = _load_config(config_path)
        out = {"config_path": config_path, "source_name": config.source_name}
        logger.info("Config loaded, source=%s", config.source_name)
        return out

    @task
    def extract_json_files(info: dict) -> dict:
        from src.extract import extract_records

        raw_dir = _PROJECT / "data" / "raw" / info["source_name"]
        logger.info("Extracting JSON from %s", raw_dir)
        files = list(raw_dir.glob("*.json"))
        records = extract_records(raw_dir)
        logger.info("Extracted %d files, %d records", len(files), len(records))
        return {
            "config_path": info["config_path"],
            "source_name": info["source_name"],
            "records": records,
            "file_count": len(files),
        }

    @task
    def inspect_schema(data: dict) -> dict:
        from src.config_loader import load_config
        from src.schema_inspector import inspect_schema as _inspect, save_schema_report

        config = load_config(data["config_path"])
        logger.info("Inspecting schema for %s", config.source_name)
        report = _inspect(data["records"])
        save_schema_report(report, config.source_name, reports_dir=_PROJECT / "data" / "reports")
        logger.info("Schema report saved")
        return data

    @task
    def flatten_root_records(data: dict) -> dict:
        from src.config_loader import load_config
        from src.flatten import flatten_records

        config = load_config(data["config_path"])
        logger.info("Flattening %d records", len(data["records"]))
        flattened = flatten_records(data["records"], config.flatten_fields)
        logger.info("Flatten complete: %d records", len(flattened))
        return {
            "config_path": data["config_path"],
            "source_name": data["source_name"],
            "file_count": data["file_count"],
            "input_record_count": len(data["records"]),
            "flattened": flattened,
        }

    @task
    def explode_nested_arrays(data: dict) -> dict:
        from src.config_loader import load_config
        from src.explode import explode_all_fields

        config = load_config(data["config_path"])
        logger.info("Exploding arrays in %d records", len(data["flattened"]))
        result = explode_all_fields(
            data["flattened"],
            config.explode_fields,
            config.primary_key,
            config.root_table,
        )
        serializable = {
            "root_records": result.root_records,
            "child_tables": result.child_tables,
            "rejected_child_tables": result.rejected_child_tables,
        }
        logger.info("Explode complete: %d root rows, %d child tables", len(result.root_records), len(result.child_tables))
        return {**data, "result": serializable}

    @task
    def validate_outputs(data: dict) -> dict:
        from src.config_loader import load_config
        from src.explode import ExplodeResult
        from src.validate import validate_result

        config = load_config(data["config_path"])
        result = ExplodeResult(
            root_records=data["result"]["root_records"],
            child_tables=data["result"]["child_tables"],
            rejected_child_tables=data["result"].get("rejected_child_tables", {}),
        )
        logger.info("Validating outputs")
        v = validate_result(
            result,
            config.primary_key,
            config.source_name,
            rejected_dir=_PROJECT / "data" / "rejected",
        )
        valid_ser = {"root_records": v.valid.root_records, "child_tables": v.valid.child_tables}
        cfg_ser = {
            "source_name": config.source_name,
            "root_table": config.root_table,
            "output": {
                "write_processed_csv": config.output.write_processed_csv,
                "load_to_sqlite": config.output.load_to_sqlite,
            },
        }
        logger.info("Validation complete: %d valid root rows", len(v.valid.root_records))
        return {
            **data,
            "valid": valid_ser,
            "config": cfg_ser,
            "rejected_root_count": v.rejected_root_count,
            "rejected_child_count": v.rejected_child_count,
        }

    @task
    def load_structured_tables(data: dict) -> dict:
        from src.config_loader import OutputConfig, PipelineConfig
        from src.explode import ExplodeResult
        from src.load import load_to_sqlite
        from src.write_processed import write_processed_csv

        cfg = data["config"]
        output = OutputConfig(
            write_processed_csv=cfg["output"]["write_processed_csv"],
            load_to_sqlite=cfg["output"]["load_to_sqlite"],
        )
        config = PipelineConfig(
            source_name=cfg["source_name"],
            root_table=cfg["root_table"],
            primary_key="",
            flatten_fields=(),
            explode_fields=(),
            output=output,
        )
        valid = ExplodeResult(
            root_records=data["valid"]["root_records"],
            child_tables=data["valid"]["child_tables"],
        )
        logger.info("Loading structured tables")
        if config.output.write_processed_csv:
            write_processed_csv(
                valid,
                config.root_table,
                config.source_name,
                output_dir=_PROJECT / "data" / "processed",
            )
        load_to_sqlite(valid, config, db_path=_PROJECT / "sql" / "normalized.db")
        logger.info("Load complete")
        return data

    @task
    def generate_run_report(data: dict) -> None:
        from src.explode import ExplodeResult
        from src.report import generate_run_report

        result = ExplodeResult(
            root_records=data["valid"]["root_records"],
            child_tables=data["valid"]["child_tables"],
        )
        logger.info("Generating run report")
        generate_run_report(
            source_name=data["source_name"],
            file_count=data["file_count"],
            input_record_count=data["input_record_count"],
            result=result,
            root_table=data["config"]["root_table"],
            rejected_root_count=data["rejected_root_count"],
            rejected_child_count=data["rejected_child_count"],
            reports_dir=_PROJECT / "data" / "reports",
        )
        logger.info("Run report generated")

    info = load_config(_get_config_path())
    extracted = extract_json_files(info)
    inspected = inspect_schema(extracted)
    flattened = flatten_root_records(inspected)
    exploded = explode_nested_arrays(flattened)
    validated = validate_outputs(exploded)
    loaded = load_structured_tables(validated)
    generate_run_report(loaded)


json_normalization_pipeline()
