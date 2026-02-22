"""Integration tests for `ado wiql list` command."""

import pytest
from typer.testing import CliRunner
from src.cli.ado import app
from src.common import ado_wiql_store

runner = CliRunner()


class TestWiqlList:
    """Tests for the `ado wiql list` command."""

    def test_list_empty(self, tmp_path, monkeypatch):
        """Test listing when no aliases exist."""
        monkeypatch.setattr(ado_wiql_store, "get_db_path", lambda: tmp_path / "test.db")

        result = runner.invoke(app, ["wiql", "list"])

        assert result.exit_code == 0
        assert "No saved query aliases" in result.output
        assert "ado wiql save" in result.output

    def test_list_with_aliases(self, tmp_path, monkeypatch):
        """Test listing when aliases exist."""
        monkeypatch.setattr(ado_wiql_store, "get_db_path", lambda: tmp_path / "test.db")

        # Save some aliases
        runner.invoke(app, [
            "wiql", "save",
            "--alias", "mybugs",
            "--query-id", "12345678-1234-1234-1234-123456789abc"
        ])
        runner.invoke(app, [
            "wiql", "save",
            "--alias", "sprint-tasks",
            "--query-id", "aaaaaaaa-bbbb-cccc-dddd-eeeeeeeeeeee"
        ])

        result = runner.invoke(app, ["wiql", "list"])

        assert result.exit_code == 0
        assert "mybugs" in result.output
        assert "sprint-tasks" in result.output
        assert "12345678-1234-1234-1234-123456789abc" in result.output
        assert "Alias" in result.output
        assert "Query ID" in result.output
        assert "Created At" in result.output
