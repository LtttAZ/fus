"""Integration tests for ado project remove command."""

import pytest
from pathlib import Path
from unittest.mock import patch


def get_db_path(config_dir: str) -> Path:
    """Get the path to ado.db database file."""
    return Path(config_dir) / ".fus" / "ado.db"


class TestProjectRemove:
    """Test project remove command."""

    def test_remove_existing_project(self, runner, mock_config_dir):
        """Test removing an existing project from the list."""
        from src.cli.ado import app
        from src.common import ado_project_db

        # Add project first
        with patch.object(ado_project_db, 'get_db_path', return_value=get_db_path(mock_config_dir)):
            ado_project_db.add_project("ProjectToRemove")

        # Remove it
        with patch.object(ado_project_db, 'get_db_path', return_value=get_db_path(mock_config_dir)):
            result = runner.invoke(app, ["project", "remove", "ProjectToRemove"])

        assert result.exit_code == 0
        assert "Removed project 'ProjectToRemove' from the list." in result.stdout

        # Verify project was removed
        with patch.object(ado_project_db, 'get_db_path', return_value=get_db_path(mock_config_dir)):
            projects = ado_project_db.list_projects()
        assert "ProjectToRemove" not in projects

    def test_remove_nonexistent_project(self, runner, mock_config_dir):
        """Test removing a project that doesn't exist."""
        from src.cli.ado import app
        from src.common import ado_project_db

        with patch.object(ado_project_db, 'get_db_path', return_value=get_db_path(mock_config_dir)):
            result = runner.invoke(app, ["project", "remove", "NonExistent"])

        assert result.exit_code == 1
        assert "Project 'NonExistent' not found in the list." in result.stdout

    def test_remove_from_empty_list(self, runner, mock_config_dir):
        """Test removing when no projects exist."""
        from src.cli.ado import app
        from src.common import ado_project_db

        with patch.object(ado_project_db, 'get_db_path', return_value=get_db_path(mock_config_dir)):
            result = runner.invoke(app, ["project", "remove", "SomeProject"])

        assert result.exit_code == 1
        assert "Project 'SomeProject' not found in the list." in result.stdout
