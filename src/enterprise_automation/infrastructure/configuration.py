"""Load and validate YAML business rule configuration."""

from pathlib import Path

import yaml
from pydantic import ValidationError

from enterprise_automation.domain.exceptions import ConfigurationError
from enterprise_automation.domain.settings import EngineSettings


def load_settings(file_path: Path) -> EngineSettings:
    """Load validated settings from a YAML configuration file."""
    try:
        with file_path.open(encoding="utf-8") as file:
            raw_settings = yaml.safe_load(file)

        return EngineSettings.model_validate(raw_settings)

    except (
        OSError,
        UnicodeError,
        yaml.YAMLError,
        ValidationError,
    ) as error:
        raise ConfigurationError(
            f"Unable to load configuration: {file_path}"
        ) from error
