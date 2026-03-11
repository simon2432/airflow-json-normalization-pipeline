"""
Tests para config_loader.
"""

import tempfile
from pathlib import Path

import pytest

from src.config_loader import (
    ConfigLoadError,
    ConfigValidationError,
    OutputConfig,
    PipelineConfig,
    load_config,
    validate_config,
)


# -----------------------------------------------------------------------------
# load_config — archivo existente y válido
# -----------------------------------------------------------------------------

def test_load_config_ecommerce_orders():
    """Carga la config de ecommerce y verifica estructura."""
    config = load_config("configs/ecommerce_orders.yaml")
    assert isinstance(config, PipelineConfig)
    assert config.source_name == "ecommerce_orders"
    assert config.root_table == "orders"
    assert config.primary_key == "order_id"
    assert config.flatten_fields == ("customer", "shipping_address", "payment")
    assert config.explode_fields == ("items",)
    assert config.output.write_processed_csv is True
    assert config.output.load_to_sqlite is True
    assert config.child_table_prefix == "orders_"


def test_load_config_user_events():
    """Carga la config de user_events sin flatten ni explode."""
    config = load_config("configs/user_events.yaml")
    assert config.source_name == "user_events"
    assert config.root_table == "events"
    assert config.primary_key == "event_id"
    assert config.flatten_fields == ()
    assert config.explode_fields == ()
    assert config.output.write_processed_csv is False
    assert config.output.load_to_sqlite is True


# -----------------------------------------------------------------------------
# load_config — errores de carga
# -----------------------------------------------------------------------------

def test_load_config_file_not_found():
    """Archivo inexistente lanza ConfigLoadError."""
    with pytest.raises(ConfigLoadError, match="no encontrado"):
        load_config("configs/no_existe.yaml")


def test_load_config_invalid_yaml():
    """YAML inválido lanza ConfigLoadError."""
    with tempfile.NamedTemporaryFile(suffix=".yaml", delete=False) as f:
        f.write(b"invalid: yaml: [unbalanced")
        path = f.name
    try:
        with pytest.raises(ConfigLoadError, match="YAML inválido"):
            load_config(path)
    finally:
        Path(path).unlink(missing_ok=True)


# -----------------------------------------------------------------------------
# load_config — errores de validación
# -----------------------------------------------------------------------------

def test_load_config_missing_required():
    """Falta source_name."""
    with tempfile.NamedTemporaryFile(suffix=".yaml", delete=False) as f:
        f.write(b"root_table: t\nprimary_key: id\nflatten_fields: []\nexplode_fields: []")
        path = f.name
    try:
        with pytest.raises(ConfigValidationError, match="source_name"):
            load_config(path)
    finally:
        Path(path).unlink(missing_ok=True)


def test_load_config_missing_primary_key():
    """Falta primary_key."""
    raw = {
        "source_name": "test",
        "root_table": "t",
        "flatten_fields": [],
        "explode_fields": [],
    }
    with pytest.raises(ConfigValidationError, match="primary_key"):
        validate_config(raw)


def test_load_config_flatten_fields_wrong_type_string():
    """flatten_fields como string en vez de lista."""
    raw = {
        "source_name": "test",
        "root_table": "t",
        "primary_key": "id",
        "flatten_fields": "customer",
        "explode_fields": [],
    }
    with pytest.raises(ConfigValidationError, match="lista"):
        validate_config(raw)


def test_load_config_flatten_fields_element_not_string():
    """flatten_fields con elemento que no es string."""
    raw = {
        "source_name": "test",
        "root_table": "t",
        "primary_key": "id",
        "flatten_fields": [123],
        "explode_fields": [],
    }
    with pytest.raises(ConfigValidationError, match="string"):
        validate_config(raw)


def test_validate_config_valid_raw():
    """validate_config con dict válido devuelve PipelineConfig."""
    raw = {
        "source_name": "test",
        "root_table": "t",
        "primary_key": "id",
        "flatten_fields": ["customer"],
        "explode_fields": ["items"],
    }
    config = validate_config(raw)
    assert config.source_name == "test"
    assert config.primary_key == "id"
    assert config.flatten_fields == ("customer",)
    assert config.explode_fields == ("items",)


def test_load_config_output_defaults():
    """Sin output, se usan valores por defecto."""
    with tempfile.NamedTemporaryFile(suffix=".yaml", delete=False) as f:
        f.write(b"""
source_name: test
root_table: t
primary_key: id
flatten_fields: []
explode_fields: []
""")
        path = f.name
    try:
        config = load_config(path)
        assert config.output.write_processed_csv is True
        assert config.output.load_to_sqlite is True
    finally:
        Path(path).unlink(missing_ok=True)
