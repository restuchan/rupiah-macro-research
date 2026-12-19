import pytest

from rupiah_research.utils.config import (
    ConfigError,
    load_config,
    load_yaml_config,
    validate_config,
)


def test_load_yaml_config_success(tmp_path):
    config_file = tmp_path / "sample.yaml"
    config_file.write_text(
        "application:\n  name: test-project\n",
        encoding="utf-8",
    )

    result = load_yaml_config(config_file)

    assert result["application"]["name"] == "test-project"


def test_load_yaml_config_missing_file(tmp_path):
    config_file = tmp_path / "missing.yaml"

    with pytest.raises(ConfigError, match="not found"):
        load_yaml_config(config_file)


def test_load_yaml_config_invalid_yaml(tmp_path):
    config_file = tmp_path / "invalid.yaml"
    config_file.write_text("application: [invalid", encoding="utf-8")

    with pytest.raises(ConfigError, match="Invalid YAML syntax"):
        load_yaml_config(config_file)


def test_load_yaml_config_invalid_root(tmp_path):
    config_file = tmp_path / "invalid_root.yaml"
    config_file.write_text("- item_one\n- item_two\n", encoding="utf-8")

    with pytest.raises(ConfigError, match="root must be a YAML mapping"):
        load_yaml_config(config_file)


def test_validate_config_missing_sections():
    config = {"project": {}}

    with pytest.raises(ConfigError, match="Missing required sections"):
        validate_config(config, "project")


def test_load_config_success():
    configurations = load_config()

    assert "project" in configurations
    assert "data_sources" in configurations
    assert "research" in configurations
