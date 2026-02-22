"""Integration tests for `ado wiql remove` command."""

import pytest
from typer.testing import CliRunner
from src.cli.ado import app
from src.common import ado_wiql_store

runner = CliRunner()


class TestWiqlRemove:
    """Tests for the `ado wiql remove` command."""

    def test_remove_existing_alias(self, tmp_path, monkeypatch):
        """Test removing an existing alias."""
        monkeypatch.setattr(ado_wiql_store, "get_db_path", lambda: tmp_path / "test.db")

        # Create alias first
        runner.invoke(app, [
            "wiql", "save",
            "--alias", "mybugs",
            "--query-id", "12345678-1234-1234-1234-123456789abc"
        ])

        result = runner.invoke(app, ["wiql", "remove", "--alias", "mybugs"])

        assert result.exit_code == 0
        assert "Removed alias 'mybugs'" in result.output

        # Verify it's gone
        list_result = runner.invoke(app, ["wiql", "list"])
        assert "mybugs" not in list_result.output

    def test_remove_nonexistent_alias(self, tmp_path, monkeypatch):
        """Test removing an alias that doesn't exist (idempotent)."""
        monkeypatch.setattr(ado_wiql_store, "get_db_path", lambda: tmp_path / "test.db")

        result = runner.invoke(app, ["wiql", "remove", "--alias", "nonexistent"])

        assert result.exit_code == 0
        assert "not found" in result.output

    def test_remove_missing_alias(self):
        """Test that missing --alias is rejected."""
        result = runner.invoke(app, ["wiql", "remove"])

        assert result.exit_code != 0
