"""Load and validate pipeline YAML configuration files."""

from dataclasses import dataclass
from pathlib import Path
from typing import Any

import yaml


class ConfigError(Exception):
    pass


class ConfigLoadError(ConfigError):
    """Raised when a config file cannot be read or parsed."""
    pass


class ConfigValidationError(ConfigError):
    """Raised when config content does not match the expected schema."""
    pass


@dataclass(frozen=True)
class OutputConfig:
    """Output toggles for processed CSV and SQLite load."""
    write_processed_csv: bool = True
    load_to_sqlite: bool = True


@dataclass(frozen=True)
class PipelineConfig:
    """Pipeline contract for source, root table, PK, flatten, and explode fields."""
    source_name: str
    root_table: str
    primary_key: str
    flatten_fields: tuple[str, ...]
    explode_fields: tuple[str, ...]
    output: OutputConfig


_REQUIRED_KEYS = ("source_name", "root_table", "primary_key")
_LIST_KEYS = ("flatten_fields", "explode_fields")


def _validate_required(raw: dict[str, Any]) -> None:
    missing = [k for k in _REQUIRED_KEYS if k not in raw]
    if missing:
        raise ConfigValidationError(
            f"Missing required fields: {', '.join(missing)}"
        )


def _validate_types(raw: dict[str, Any]) -> None:
    for key in _REQUIRED_KEYS:
        val = raw.get(key)
        if not isinstance(val, str):
            raise ConfigValidationError(
                f"'{key}' must be a string, got: {type(val).__name__}"
            )
        if not val.strip():
            raise ConfigValidationError(f"'{key}' cannot be empty")

    for key in _LIST_KEYS:
        val = raw.get(key, [])
        if not isinstance(val, list):
            raise ConfigValidationError(
                f"'{key}' must be a list, got: {type(val).__name__}"
            )
        for i, item in enumerate(val):
            if not isinstance(item, str):
                raise ConfigValidationError(
                    f"'{key}[{i}]' must be a string, got: {type(item).__name__}"
                )


def _parse_output(raw: dict[str, Any]) -> OutputConfig:
    out = raw.get("output")
    if out is None:
        return OutputConfig()

    if not isinstance(out, dict):
        raise ConfigValidationError(
            "'output' must be an object, got: "
            f"{type(out).__name__}"
        )

    write_csv = out.get("write_processed_csv", True)
    load_db = out.get("load_to_sqlite", True)

    if not isinstance(write_csv, bool):
        raise ConfigValidationError(
            "'output.write_processed_csv' must be a bool"
        )
    if not isinstance(load_db, bool):
        raise ConfigValidationError(
            "'output.load_to_sqlite' must be a bool"
        )

    return OutputConfig(
        write_processed_csv=write_csv,
        load_to_sqlite=load_db,
    )


def _raw_to_config(raw: dict[str, Any]) -> PipelineConfig:
    _validate_required(raw)
    _validate_types(raw)

    output = _parse_output(raw)

    return PipelineConfig(
        source_name=raw["source_name"].strip(),
        root_table=raw["root_table"].strip(),
        primary_key=raw["primary_key"].strip(),
        flatten_fields=tuple(str(f).strip() for f in raw.get("flatten_fields", [])),
        explode_fields=tuple(str(e).strip() for e in raw.get("explode_fields", [])),
        output=output,
    )


def validate_config(raw: dict[str, Any]) -> PipelineConfig:
    """Validate a raw config dictionary and return a `PipelineConfig`."""
    if not isinstance(raw, dict):
        raise ConfigValidationError(
            f"Expected a dict, got: {type(raw).__name__}"
        )
    return _raw_to_config(raw)


def load_config(config_path: str | Path) -> PipelineConfig:
    """Read YAML config from disk, validate it, and return a `PipelineConfig`."""
    path = Path(config_path)
    if not path.exists():
        raise ConfigLoadError(f"File not found: {path}")

    try:
        content = path.read_text(encoding="utf-8")
    except OSError as e:
        raise ConfigLoadError(f"Could not read file: {e}")

    try:
        raw = yaml.safe_load(content)
    except yaml.YAMLError as e:
        raise ConfigLoadError(f"Invalid YAML: {e}")

    if raw is None:
        raw = {}
    if not isinstance(raw, dict):
        raise ConfigValidationError(
            f"YAML root must be an object, got: "
            f"{type(raw).__name__}"
        )

    return _raw_to_config(raw)
