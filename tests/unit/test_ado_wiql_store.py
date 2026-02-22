"""Unit tests for ado_wiql_store module."""

import pytest
from src.common import ado_wiql_store


class TestWiqlAliasStorage:
    """Tests for WIQL alias storage operations."""

    def test_save_and_get_alias(self, tmp_path, monkeypatch):
        """Test saving and retrieving an alias."""
        monkeypatch.setattr(ado_wiql_store, "get_db_path", lambda: tmp_path / "test.db")

        ado_wiql_store.save_alias("mybugs", "12345678-1234-1234-1234-123456789abc")

        query_id = ado_wiql_store.get_query_id("mybugs")
        assert query_id == "12345678-1234-1234-1234-123456789abc"

    def test_alias_exists(self, tmp_path, monkeypatch):
        """Test checking if an alias exists."""
        monkeypatch.setattr(ado_wiql_store, "get_db_path", lambda: tmp_path / "test.db")

        assert ado_wiql_store.alias_exists("mybugs") is False

        ado_wiql_store.save_alias("mybugs", "12345678-1234-1234-1234-123456789abc")

        assert ado_wiql_store.alias_exists("mybugs") is True

    def test_list_aliases(self, tmp_path, monkeypatch):
        """Test listing all aliases."""
        monkeypatch.setattr(ado_wiql_store, "get_db_path", lambda: tmp_path / "test.db")

        ado_wiql_store.save_alias("alias1", "11111111-1111-1111-1111-111111111111")
        ado_wiql_store.save_alias("alias2", "22222222-2222-2222-2222-222222222222")

        aliases = ado_wiql_store.list_aliases()

        assert len(aliases) == 2
        alias_names = [a.alias for a in aliases]
        assert "alias1" in alias_names
        assert "alias2" in alias_names

    def test_remove_alias(self, tmp_path, monkeypatch):
        """Test removing an alias."""
        monkeypatch.setattr(ado_wiql_store, "get_db_path", lambda: tmp_path / "test.db")

        ado_wiql_store.save_alias("mybugs", "12345678-1234-1234-1234-123456789abc")
        assert ado_wiql_store.alias_exists("mybugs") is True

        removed = ado_wiql_store.remove_alias("mybugs")

        assert removed is True
        assert ado_wiql_store.alias_exists("mybugs") is False

    def test_remove_nonexistent_alias(self, tmp_path, monkeypatch):
        """Test removing an alias that doesn't exist."""
        monkeypatch.setattr(ado_wiql_store, "get_db_path", lambda: tmp_path / "test.db")

        removed = ado_wiql_store.remove_alias("nonexistent")

        assert removed is False

    def test_save_duplicate_alias_raises(self, tmp_path, monkeypatch):
        """Test that saving a duplicate alias raises ValueError."""
        monkeypatch.setattr(ado_wiql_store, "get_db_path", lambda: tmp_path / "test.db")

        ado_wiql_store.save_alias("mybugs", "12345678-1234-1234-1234-123456789abc")

        with pytest.raises(ValueError, match="already exists"):
            ado_wiql_store.save_alias("mybugs", "99999999-9999-9999-9999-999999999999")

    def test_get_query_id_not_found(self, tmp_path, monkeypatch):
        """Test getting query ID for non-existent alias returns None."""
        monkeypatch.setattr(ado_wiql_store, "get_db_path", lambda: tmp_path / "test.db")

        query_id = ado_wiql_store.get_query_id("nonexistent")

        assert query_id is None
