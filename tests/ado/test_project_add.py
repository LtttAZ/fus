"""Integration tests for ado project add command."""

import pytest
from pathlib import Path
from unittest.mock import patch


def get_db_path(config_dir: str) -> Path:
    """Get the path to ado.db database file."""
    return Path(config_dir) / ".fus" / "ado.db"


class TestProjectAdd:
    """Test project add command."""

    def test_add_new_project(self, runner, mock_config_dir):
        """Test adding a new project to the list."""
        from src.cli.ado import app
        from src.common import ado_project_db

        with patch.object(ado_project_db, 'get_db_path', return_value=get_db_path(mock_config_dir)):
            result = runner.invoke(app, ["project", "add", "NewProject"])

        assert result.exit_code == 0
        assert "Added project 'NewProject' to the list." in result.stdout

        # Verify project was added
        with patch.object(ado_project_db, 'get_db_path', return_value=get_db_path(mock_config_dir)):
            projects = ado_project_db.list_projects()
        assert "NewProject" in projects

    def test_add_duplicate_project(self, runner, mock_config_dir):
        """Test adding a duplicate project shows message."""
        from src.cli.ado import app
        from src.common import ado_project_db

        # Add project first time
        with patch.object(ado_project_db, 'get_db_path', return_value=get_db_path(mock_config_dir)):
            ado_project_db.add_project("ExistingProject")

        # Try to add again
        with patch.object(ado_project_db, 'get_db_path', return_value=get_db_path(mock_config_dir)):
            result = runner.invoke(app, ["project", "add", "ExistingProject"])

        assert result.exit_code == 0
        assert "Project 'ExistingProject' is already in the list." in result.stdout

    def test_add_multiple_projects(self, runner, mock_config_dir):
        """Test adding multiple projects."""
        from src.cli.ado import app
        from src.common import ado_project_db

        with patch.object(ado_project_db, 'get_db_path', return_value=get_db_path(mock_config_dir)):
            runner.invoke(app, ["project", "add", "ProjectA"])
            runner.invoke(app, ["project", "add", "ProjectB"])
            runner.invoke(app, ["project", "add", "ProjectC"])

            projects = ado_project_db.list_projects()

        assert len(projects) == 3
        assert "ProjectA" in projects
        assert "ProjectB" in projects
        assert "ProjectC" in projects
