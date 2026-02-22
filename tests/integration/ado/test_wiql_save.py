"""Integration tests for `ado wiql save` command."""

import pytest
from typer.testing import CliRunner
from src.cli.ado import app
from src.common import ado_wiql_store

runner = CliRunner()


class TestWiqlSave:
    """Tests for the `ado wiql save` command."""

    def test_save_alias_success(self, tmp_path, monkeypatch):
        """Test saving a new alias successfully."""
        # Use temp database
        monkeypatch.setattr(ado_wiql_store, "get_db_path", lambda: tmp_path / "test.db")

        result = runner.invoke(app, [
            "wiql", "save",
            "--alias", "mybugs",
            "--query-id", "12345678-1234-1234-1234-123456789abc"
        ])

        assert result.exit_code == 0
        assert "Saved alias 'mybugs'" in result.output

    def test_save_duplicate_alias_fails(self, tmp_path, monkeypatch):
        """Test that saving a duplicate alias fails with helpful message."""
        monkeypatch.setattr(ado_wiql_store, "get_db_path", lambda: tmp_path / "test.db")

        # Save first alias
        runner.invoke(app, [
            "wiql", "save",
            "--alias", "mybugs",
            "--query-id", "12345678-1234-1234-1234-123456789abc"
        ])

        # Try to save duplicate
        result = runner.invoke(app, [
            "wiql", "save",
            "--alias", "mybugs",
            "--query-id", "99999999-9999-9999-9999-999999999999"
        ])

        assert result.exit_code == 1
        assert "already exists" in result.output
        assert "ado wiql remove" in result.output

    def test_save_invalid_alias_format(self, tmp_path, monkeypatch):
        """Test that invalid alias format is rejected."""
        monkeypatch.setattr(ado_wiql_store, "get_db_path", lambda: tmp_path / "test.db")

        result = runner.invoke(app, [
            "wiql", "save",
            "--alias", "my bugs",  # Space not allowed
            "--query-id", "12345678-1234-1234-1234-123456789abc"
        ])

        assert result.exit_code == 1
        assert "must be 1-50 characters" in result.output

    def test_save_invalid_query_id_format(self, tmp_path, monkeypatch):
        """Test that invalid query ID format is rejected."""
        monkeypatch.setattr(ado_wiql_store, "get_db_path", lambda: tmp_path / "test.db")

        result = runner.invoke(app, [
            "wiql", "save",
            "--alias", "mybugs",
            "--query-id", "not-a-valid-uuid"
        ])

        assert result.exit_code == 1
        assert "must be a valid UUID" in result.output

    def test_save_alias_too_long(self, tmp_path, monkeypatch):
        """Test that alias over 50 characters is rejected."""
        monkeypatch.setattr(ado_wiql_store, "get_db_path", lambda: tmp_path / "test.db")

        result = runner.invoke(app, [
            "wiql", "save",
            "--alias", "a" * 51,  # 51 characters
            "--query-id", "12345678-1234-1234-1234-123456789abc"
        ])

        assert result.exit_code == 1
        assert "must be 1-50 characters" in result.output

    def test_save_missing_alias(self):
        """Test that missing --alias is rejected."""
        result = runner.invoke(app, [
            "wiql", "save",
            "--query-id", "12345678-1234-1234-1234-123456789abc"
        ])

        assert result.exit_code != 0

    def test_save_missing_query_id(self):
        """Test that missing --query-id is rejected."""
        result = runner.invoke(app, [
            "wiql", "save",
            "--alias", "mybugs"
        ])

        assert result.exit_code != 0
