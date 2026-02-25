"""Integration tests for ado project list command."""

import pytest
from pathlib import Path
from unittest.mock import patch


def get_db_path(config_dir: str) -> Path:
    """Get the path to ado.db database file."""
    return Path(config_dir) / ".fus" / "ado.db"


def get_config_path(config_dir: str) -> Path:
    """Get the path to ado.yaml config file."""
    return Path(config_dir) / ".fus" / "ado.yaml"


def write_config(config_path: Path, config: dict) -> None:
    """Write config dictionary to YAML file."""
    config_path.parent.mkdir(parents=True, exist_ok=True)
    import yaml
    with open(config_path, 'w') as f:
        yaml.dump(config, f)


class TestProjectList:
    """Test project list command."""

    def test_list_empty_projects(self, runner, mock_config_dir):
        """Test list command when no projects are configured."""
        from src.cli.ado import app
        from src.common import ado_project_db

        with patch.object(ado_project_db, 'get_db_path', return_value=get_db_path(mock_config_dir)):
            result = runner.invoke(app, ["project", "list"])

        assert result.exit_code == 0
        assert "No projects configured" in result.stdout
        assert "ado project add" in result.stdout

    def test_list_shows_all_projects(self, runner, mock_config_dir):
        """Test list shows all projects in order."""
        from src.cli.ado import app
        from src.common import ado_project_db

        # Add projects
        with patch.object(ado_project_db, 'get_db_path', return_value=get_db_path(mock_config_dir)):
            ado_project_db.add_project("ProjectA")
            ado_project_db.add_project("ProjectB")
            ado_project_db.add_project("ProjectC")

            result = runner.invoke(app, ["project", "list"])

        assert result.exit_code == 0
        assert "Configured projects:" in result.stdout
        assert "1. ProjectA" in result.stdout
        assert "2. ProjectB" in result.stdout
        assert "3. ProjectC" in result.stdout

    def test_list_shows_active_project(self, runner, mock_config_dir):
        """Test list marks the active project."""
        from src.cli.ado import app
        from src.common import ado_project_db

        # Add projects
        with patch.object(ado_project_db, 'get_db_path', return_value=get_db_path(mock_config_dir)):
            ado_project_db.add_project("ProjectA")
            ado_project_db.add_project("ProjectB")

        # Set active project
        config_path = get_config_path(mock_config_dir)
        write_config(config_path, {"project": "ProjectB"})

        with patch.object(ado_project_db, 'get_db_path', return_value=get_db_path(mock_config_dir)):
            result = runner.invoke(app, ["project", "list"])

        assert result.exit_code == 0
        assert "ProjectB (active)" in result.stdout
        assert "ProjectA" in result.stdout
        assert "(active)" not in result.stdout.split("ProjectA")[0] or "(active)" in result.stdout.split("ProjectA")[1].split("\n")[0]
