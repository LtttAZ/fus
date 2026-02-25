"""Integration tests for ado project switch command."""

import pytest
import yaml
from pathlib import Path
from unittest.mock import patch


def get_config_path(config_dir: str) -> Path:
    """Get the path to ado.yaml config file."""
    return Path(config_dir) / ".fus" / "ado.yaml"


def get_db_path(config_dir: str) -> Path:
    """Get the path to ado.db database file."""
    return Path(config_dir) / ".fus" / "ado.db"


def write_config(config_path: Path, config: dict) -> None:
    """Write config dictionary to YAML file."""
    config_path.parent.mkdir(parents=True, exist_ok=True)
    with open(config_path, 'w') as f:
        yaml.dump(config, f)


class TestProjectSwitch:
    """Test project switch command."""

    def test_switch_with_no_projects(self, runner, mock_config_dir):
        """Test switch command when no projects are configured."""
        from src.cli.ado import app

        result = runner.invoke(app, ["project", "switch"])

        assert result.exit_code == 0
        assert "No projects configured" in result.stdout
        assert "ado project add" in result.stdout

    def test_switch_displays_numbered_list(self, runner, mock_config_dir):
        """Test that switch displays a numbered list of projects."""
        from src.cli.ado import app
        from src.common import ado_project_db

        # Add projects to the database
        with patch.object(ado_project_db, 'get_db_path', return_value=get_db_path(mock_config_dir)):
            ado_project_db.add_project("ProjectA")
            ado_project_db.add_project("ProjectB")
            ado_project_db.add_project("ProjectC")

        # Set active project in config
        config_path = get_config_path(mock_config_dir)
        write_config(config_path, {"project": "ProjectA"})

        # Invoke switch with simulated input
        with patch.object(ado_project_db, 'get_db_path', return_value=get_db_path(mock_config_dir)):
            result = runner.invoke(app, ["project", "switch"], input="2\n")

        assert result.exit_code == 0
        assert "Select a project to switch to" in result.stdout
        assert "1. ProjectA (current)" in result.stdout
        assert "2. ProjectB" in result.stdout
        assert "3. ProjectC" in result.stdout

    def test_switch_to_valid_project_updates_config(self, runner, mock_config_dir):
        """Test switching to a valid project updates the active project."""
        from src.cli.ado import app
        from src.common import ado_project_db

        # Add projects to the database
        with patch.object(ado_project_db, 'get_db_path', return_value=get_db_path(mock_config_dir)):
            ado_project_db.add_project("ProjectA")
            ado_project_db.add_project("ProjectB")

        # Set initial active project
        config_path = get_config_path(mock_config_dir)
        write_config(config_path, {"project": "ProjectA"})

        # Switch to ProjectB (input "2")
        with patch.object(ado_project_db, 'get_db_path', return_value=get_db_path(mock_config_dir)):
            result = runner.invoke(app, ["project", "switch"], input="2\n")

        assert result.exit_code == 0
        assert "Switched to project: ProjectB" in result.stdout

        # Verify config was updated
        with open(config_path, 'r') as f:
            config = yaml.safe_load(f)
        assert config["project"] == "ProjectB"

    def test_switch_with_invalid_number_shows_error(self, runner, mock_config_dir):
        """Test that invalid number selection shows error."""
        from src.cli.ado import app
        from src.common import ado_project_db

        # Add projects
        with patch.object(ado_project_db, 'get_db_path', return_value=get_db_path(mock_config_dir)):
            ado_project_db.add_project("ProjectA")

        # Set active project
        config_path = get_config_path(mock_config_dir)
        write_config(config_path, {"project": "ProjectA"})

        # Try to switch with invalid number (input "99")
        with patch.object(ado_project_db, 'get_db_path', return_value=get_db_path(mock_config_dir)):
            result = runner.invoke(app, ["project", "switch"], input="99\n")

        assert result.exit_code == 1
        assert "Invalid selection" in result.stdout

        # Verify config was NOT changed
        with open(config_path, 'r') as f:
            config = yaml.safe_load(f)
        assert config["project"] == "ProjectA"

    def test_switch_with_non_numeric_input_shows_error(self, runner, mock_config_dir):
        """Test that non-numeric input shows error."""
        from src.cli.ado import app
        from src.common import ado_project_db

        # Add projects
        with patch.object(ado_project_db, 'get_db_path', return_value=get_db_path(mock_config_dir)):
            ado_project_db.add_project("ProjectA")

        # Set active project
        config_path = get_config_path(mock_config_dir)
        write_config(config_path, {"project": "ProjectA"})

        # Try to switch with non-numeric input
        with patch.object(ado_project_db, 'get_db_path', return_value=get_db_path(mock_config_dir)):
            result = runner.invoke(app, ["project", "switch"], input="abc\n")

        assert result.exit_code == 1
        assert "valid number" in result.stdout.lower()

    def test_switch_with_empty_input_cancels(self, runner, mock_config_dir):
        """Test that empty input cancels without changing project."""
        from src.cli.ado import app
        from src.common import ado_project_db

        # Add projects
        with patch.object(ado_project_db, 'get_db_path', return_value=get_db_path(mock_config_dir)):
            ado_project_db.add_project("ProjectA")

        # Set active project
        config_path = get_config_path(mock_config_dir)
        write_config(config_path, {"project": "ProjectA"})

        # Cancel with empty input
        with patch.object(ado_project_db, 'get_db_path', return_value=get_db_path(mock_config_dir)):
            result = runner.invoke(app, ["project", "switch"], input="\n")

        assert result.exit_code == 0

        # Verify config was NOT changed
        with open(config_path, 'r') as f:
            config = yaml.safe_load(f)
        assert config["project"] == "ProjectA"
