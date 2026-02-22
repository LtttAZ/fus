"""Integration tests for `ado wiql` query execution command."""

import pytest
from typer.testing import CliRunner
from unittest.mock import patch, MagicMock
from src.cli.ado import app
from src.common import ado_wiql_store
from src.common.ado_exceptions import AdoAuthError

runner = CliRunner()


class TestWiqlExecute:
    """Tests for the `ado wiql` query execution command."""

    def test_execute_by_alias_not_found(self, tmp_path, monkeypatch):
        """Test executing with non-existent alias shows helpful message."""
        monkeypatch.setattr(ado_wiql_store, "get_db_path", lambda: tmp_path / "test.db")

        result = runner.invoke(app, ["wiql", "--alias", "nonexistent"])

        assert result.exit_code == 1
        assert "not found" in result.output

    def test_execute_neither_alias_nor_query_id(self):
        """Test that error is shown when neither option is provided."""
        result = runner.invoke(app, ["wiql"])

        assert result.exit_code == 1
        assert "Must specify either --alias or --query-id" in result.output

    def test_execute_both_alias_and_query_id(self):
        """Test that error is shown when both options are provided."""
        result = runner.invoke(app, [
            "wiql",
            "--alias", "mybugs",
            "--query-id", "12345678-1234-1234-1234-123456789abc"
        ])

        assert result.exit_code == 1
        assert "Cannot specify both --alias and --query-id" in result.output

    @patch("src.cli.ado.AdoConfig")
    @patch("src.common.ado_client.AdoClient")
    def test_execute_by_query_id_success(self, mock_client_class, mock_config_class, tmp_path, monkeypatch):
        """Test executing query by direct query ID."""
        monkeypatch.setattr(ado_wiql_store, "get_db_path", lambda: tmp_path / "test.db")

        # Mock the config
        mock_config = MagicMock()
        mock_config.org = "TestOrg"
        mock_config.project = "TestProject"
        mock_config.server = "https://dev.azure.com"
        mock_config.wiql.columns = ["id", "title", "type", "state", "assigned_to"]
        mock_config.wiql.column_names = ["ID", "Title", "Type", "State", "Assigned"]
        mock_config.wiql.open = False
        mock_config_class.return_value = mock_config

        # Mock the client and work items
        mock_client = MagicMock()
        mock_work_item = MagicMock()
        mock_work_item.id = 12345
        mock_work_item.fields = {
            "System.Title": "Test Bug",
            "System.WorkItemType": "Bug",
            "System.State": "Active",
            "System.AssignedTo": {"displayName": "John Doe"}
        }
        mock_client.execute_query_by_id.return_value = [mock_work_item]
        mock_client_class.return_value = mock_client

        with patch.dict("os.environ", {"ADO_PAT": "fake-token"}):
            result = runner.invoke(app, [
                "wiql", "--query-id", "12345678-1234-1234-1234-123456789abc"
            ])

        assert result.exit_code == 0
        mock_client.execute_query_by_id.assert_called_once()

    @patch("src.common.ado_client.AdoClient")
    def test_execute_no_results(self, mock_client_class, tmp_path, monkeypatch):
        """Test message when query returns no work items."""
        monkeypatch.setattr(ado_wiql_store, "get_db_path", lambda: tmp_path / "test.db")

        mock_client = MagicMock()
        mock_client.execute_query_by_id.return_value = []
        mock_client_class.return_value = mock_client

        with patch.dict("os.environ", {"ADO_PAT": "fake-token"}):
            result = runner.invoke(app, [
                "wiql", "--query-id", "12345678-1234-1234-1234-123456789abc"
            ])

        assert result.exit_code == 0
        assert "No work items found" in result.output

    @patch("src.common.ado_client.AdoClient")
    def test_execute_with_top_parameter(self, mock_client_class, tmp_path, monkeypatch):
        """Test that --top parameter is passed to query execution."""
        monkeypatch.setattr(ado_wiql_store, "get_db_path", lambda: tmp_path / "test.db")

        mock_client = MagicMock()
        mock_client.execute_query_by_id.return_value = []
        mock_client_class.return_value = mock_client

        with patch.dict("os.environ", {"ADO_PAT": "fake-token"}):
            result = runner.invoke(app, [
                "wiql", "--query-id", "12345678-1234-1234-1234-123456789abc",
                "--top", "10"
            ])

        assert result.exit_code == 0
        mock_client.execute_query_by_id.assert_called_once_with(
            "12345678-1234-1234-1234-123456789abc",
            top=10
        )
