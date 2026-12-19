"""Centralized YAML configuration loading and validation."""

from pathlib import Path
from typing import Any

import yaml


class ConfigError(Exception):
    """Raised when a configuration file is missing or invalid."""


CONFIG_FILES = {
    "project": "project.yaml",
    "data_sources": "data_sources.yaml",
    "research": "research.yaml",
}

REQUIRED_TOP_LEVEL_KEYS = {
    "project": ["project", "research", "environment", "storage"],
    "data_sources": ["data_sources", "alignment", "validation"],
    "research": ["research_design", "research_questions", "econometric_model"],
}


def get_project_root() -> Path:
    """Return the repository root directory."""
    return Path(__file__).resolve().parents[3]


def load_yaml_config(path: str | Path) -> dict[str, Any]:
    """Load one YAML file and ensure its root is a mapping."""
    config_path = Path(path)

    if not config_path.is_file():
        raise ConfigError(f"Configuration file not found: {config_path}")

    try:
        with config_path.open("r", encoding="utf-8") as file:
            data = yaml.safe_load(file)
    except yaml.YAMLError as exc:
        raise ConfigError(f"Invalid YAML syntax in {config_path}: {exc}") from exc
    except OSError as exc:
        raise ConfigError(
            f"Unable to read configuration file {config_path}: {exc}"
        ) from exc

    if not isinstance(data, dict):
        raise ConfigError(f"Configuration root must be a YAML mapping: {config_path}")

    return data


def validate_config(
    config: dict[str, Any],
    config_name: str,
) -> None:
    """Validate required top-level configuration sections."""
    required_keys = REQUIRED_TOP_LEVEL_KEYS[config_name]

    missing_keys = [key for key in required_keys if key not in config]

    if missing_keys:
        raise ConfigError(
            f"Missing required sections in {config_name}.yaml: "
            f"{', '.join(missing_keys)}"
        )


def load_config(
    config_dir: str | Path | None = None,
) -> dict[str, dict[str, Any]]:
    """Load and validate all project configuration files."""
    if config_dir is None:
        config_dir = get_project_root() / "config"

    config_path = Path(config_dir)
    configurations = {}

    for config_name, filename in CONFIG_FILES.items():
        file_path = config_path / filename
        config = load_yaml_config(file_path)
        validate_config(config, config_name)
        configurations[config_name] = config

    return configurations
