"""Carga y valida configs YAML del pipeline."""

from dataclasses import dataclass
from pathlib import Path
from typing import Any

import yaml


class ConfigError(Exception):
    pass


class ConfigLoadError(ConfigError):
    """Falló la lectura o el parseo del archivo."""
    pass


class ConfigValidationError(ConfigError):
    """El contenido no cumple el schema esperado."""
    pass


@dataclass(frozen=True)
class OutputConfig:
    """Si escribir CSV intermedio y si cargar a SQLite."""
    write_processed_csv: bool = True
    load_to_sqlite: bool = True


@dataclass(frozen=True)
class PipelineConfig:
    """Source, tabla root, PK, campos a flattenear/explotar y opciones de salida."""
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
            f"Faltan campos obligatorios: {', '.join(missing)}"
        )


def _validate_types(raw: dict[str, Any]) -> None:
    for key in _REQUIRED_KEYS:
        val = raw.get(key)
        if not isinstance(val, str):
            raise ConfigValidationError(
                f"'{key}' debe ser un string, se recibió: {type(val).__name__}"
            )
        if not val.strip():
            raise ConfigValidationError(f"'{key}' no puede estar vacío")

    for key in _LIST_KEYS:
        val = raw.get(key, [])
        if not isinstance(val, list):
            raise ConfigValidationError(
                f"'{key}' debe ser una lista, se recibió: {type(val).__name__}"
            )
        for i, item in enumerate(val):
            if not isinstance(item, str):
                raise ConfigValidationError(
                    f"'{key}[{i}]' debe ser un string, se recibió: {type(item).__name__}"
                )


def _parse_output(raw: dict[str, Any]) -> OutputConfig:
    out = raw.get("output")
    if out is None:
        return OutputConfig()

    if not isinstance(out, dict):
        raise ConfigValidationError(
            "'output' debe ser un objeto, se recibió: "
            f"{type(out).__name__}"
        )

    write_csv = out.get("write_processed_csv", True)
    load_db = out.get("load_to_sqlite", True)

    if not isinstance(write_csv, bool):
        raise ConfigValidationError(
            "'output.write_processed_csv' debe ser bool"
        )
    if not isinstance(load_db, bool):
        raise ConfigValidationError(
            "'output.load_to_sqlite' debe ser bool"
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
    """Valida un dict y devuelve PipelineConfig. Lanza ConfigValidationError si falla."""
    if not isinstance(raw, dict):
        raise ConfigValidationError(
            f"Se esperaba un dict, se recibió: {type(raw).__name__}"
        )
    return _raw_to_config(raw)


def load_config(config_path: str | Path) -> PipelineConfig:
    """Lee el YAML, valida y devuelve PipelineConfig."""
    path = Path(config_path)
    if not path.exists():
        raise ConfigLoadError(f"Archivo no encontrado: {path}")

    try:
        content = path.read_text(encoding="utf-8")
    except OSError as e:
        raise ConfigLoadError(f"No se pudo leer el archivo: {e}")

    try:
        raw = yaml.safe_load(content)
    except yaml.YAMLError as e:
        raise ConfigLoadError(f"YAML inválido: {e}")

    if raw is None:
        raw = {}
    if not isinstance(raw, dict):
        raise ConfigValidationError(
            f"La raíz del YAML debe ser un objeto, se recibió: "
            f"{type(raw).__name__}"
        )

    return _raw_to_config(raw)
