"""Tests for YAML business rule configuration."""

from pathlib import Path

import pytest
import yaml

from enterprise_automation.domain.exceptions import ConfigurationError
from enterprise_automation.infrastructure.configuration import (
    load_settings,
)

pytestmark = pytest.mark.unit

CONFIG_PATH = Path(__file__).resolve().parents[2] / "config" / "validation_rules.yaml"


def test_load_valid_configuration():
    settings = load_settings(CONFIG_PATH)

    assert settings.version == 1
    assert len(settings.rules) == 15
    assert "USD" in settings.validation.allowed_currencies


def test_missing_configuration_file(tmp_path):
    with pytest.raises(ConfigurationError):
        load_settings(tmp_path / "missing.yaml")


def test_invalid_yaml(tmp_path):
    path = tmp_path / "invalid.yaml"
    path.write_text("rules: [", encoding="utf-8")

    with pytest.raises(ConfigurationError):
        load_settings(path)


@pytest.mark.parametrize(
    "invalid_case",
    [
        "missing_rule",
        "unknown_rule",
        "invalid_severity",
        "invalid_pattern",
        "unknown_field",
        "empty_currencies",
        "unsupported_version",
    ],
)
def test_invalid_configuration(tmp_path, invalid_case):
    data = yaml.safe_load(CONFIG_PATH.read_text(encoding="utf-8"))

    match invalid_case:
        case "missing_rule":
            del data["rules"]["BR-001"]

        case "unknown_rule":
            data["rules"]["BR-999"] = {
                "enabled": True,
                "severity": "High",
            }

        case "invalid_severity":
            data["rules"]["BR-001"]["severity"] = "Unknown"

        case "invalid_pattern":
            data["validation"]["transaction_id_pattern"] = "["

        case "unknown_field":
            data["validation"]["required_fields"].append("unknown_field")

        case "empty_currencies":
            data["validation"]["allowed_currencies"] = []

        case "unsupported_version":
            data["version"] = 999

    path = tmp_path / "invalid_configuration.yaml"
    path.write_text(yaml.safe_dump(data), encoding="utf-8")

    with pytest.raises(ConfigurationError):
        load_settings(path)
