"""Tests for config_loader."""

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


def test_load_config_ecommerce_orders():
    """Load ecommerce config and validate core fields."""
    config = load_config("configs/ecommerce_orders.yaml")
    assert isinstance(config, PipelineConfig)
    assert config.source_name == "ecommerce_orders"
    assert config.root_table == "orders"
    assert config.primary_key == "order_id"
    assert config.flatten_fields == ("customer", "shipping_address", "payment")
    assert config.explode_fields == ("items",)
    assert config.output.write_processed_csv is True
    assert config.output.load_to_sqlite is True


def test_load_config_without_optional_lists():
    """Optional flatten/explode fields default to empty tuples."""
    with tempfile.NamedTemporaryFile(suffix=".yaml", delete=False) as f:
        f.write(
            b"""
source_name: test_source
root_table: events
primary_key: event_id
"""
        )
        path = f.name
    try:
        config = load_config(path)
        assert config.source_name == "test_source"
        assert config.root_table == "events"
        assert config.primary_key == "event_id"
        assert config.flatten_fields == ()
        assert config.explode_fields == ()
        assert config.output.write_processed_csv is True
        assert config.output.load_to_sqlite is True
    finally:
        Path(path).unlink(missing_ok=True)


def test_load_config_file_not_found():
    """Missing config file raises ConfigLoadError."""
    with pytest.raises(ConfigLoadError, match="File not found"):
        load_config("configs/no_existe.yaml")


def test_load_config_invalid_yaml():
    """Invalid YAML raises ConfigLoadError."""
    with tempfile.NamedTemporaryFile(suffix=".yaml", delete=False) as f:
        f.write(b"invalid: yaml: [unbalanced")
        path = f.name
    try:
        with pytest.raises(ConfigLoadError, match="Invalid YAML"):
            load_config(path)
    finally:
        Path(path).unlink(missing_ok=True)


def test_load_config_missing_required():
    """Missing source_name fails validation."""
    with tempfile.NamedTemporaryFile(suffix=".yaml", delete=False) as f:
        f.write(b"root_table: t\nprimary_key: id\nflatten_fields: []\nexplode_fields: []")
        path = f.name
    try:
        with pytest.raises(ConfigValidationError, match="source_name"):
            load_config(path)
    finally:
        Path(path).unlink(missing_ok=True)


def test_load_config_missing_primary_key():
    """Missing primary_key fails validation."""
    raw = {
        "source_name": "test",
        "root_table": "t",
        "flatten_fields": [],
        "explode_fields": [],
    }
    with pytest.raises(ConfigValidationError, match="primary_key"):
        validate_config(raw)


def test_load_config_flatten_fields_wrong_type_string():
    """flatten_fields as string (not list) fails validation."""
    raw = {
        "source_name": "test",
        "root_table": "t",
        "primary_key": "id",
        "flatten_fields": "customer",
        "explode_fields": [],
    }
    with pytest.raises(ConfigValidationError, match="must be a list"):
        validate_config(raw)


def test_load_config_flatten_fields_element_not_string():
    """flatten_fields with non-string item fails validation."""
    raw = {
        "source_name": "test",
        "root_table": "t",
        "primary_key": "id",
        "flatten_fields": [123],
        "explode_fields": [],
    }
    with pytest.raises(ConfigValidationError, match="must be a string"):
        validate_config(raw)


def test_validate_config_valid_raw():
    """validate_config returns PipelineConfig for valid input."""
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
    """When output block is absent, defaults are used."""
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
