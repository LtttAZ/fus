"""Integration tests for ado project command (no subcommand)."""

import pytest
import yaml
from pathlib import Path
from unittest.mock import patch


def get_config_path(config_dir: str) -> Path:
    """Get the path to ado.yaml config file."""
    return Path(config_dir) / ".fus" / "ado.yaml"


def write_config(config_path: Path, config: dict) -> None:
    """Write config dictionary to YAML file."""
    config_path.parent.mkdir(parents=True, exist_ok=True)
    with open(config_path, 'w') as f:
        yaml.dump(config, f)


class TestProjectShow:
    """Test project command without subcommand."""

    def test_show_current_project(self, runner, mock_config_dir):
        """Test showing the current active project."""
        from src.cli.ado import app

        # Set active project
        config_path = get_config_path(mock_config_dir)
        write_config(config_path, {"project": "MyActiveProject"})

        result = runner.invoke(app, ["project"])

        assert result.exit_code == 0
        assert "Current project: MyActiveProject" in result.stdout

    def test_show_no_project_configured(self, runner, mock_config_dir):
        """Test showing message when no project is configured."""
        from src.cli.ado import app

        result = runner.invoke(app, ["project"])

        assert result.exit_code == 0
        assert "No project configured" in result.stdout
        assert "ado config set --project" in result.stdout
