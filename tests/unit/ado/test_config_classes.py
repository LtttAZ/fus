"""Unit tests for config classes with YAML list and legacy string format support."""

import pytest
from src.common.ado_config import (
    RepoConfig,
    BuildConfig,
    WiqlConfig,
    get_default_config,
    DEFAULT_REPO_FIELDS,
    DEFAULT_REPO_COLUMN_NAMES,
    DEFAULT_BUILD_FIELDS,
    DEFAULT_BUILD_COLUMN_NAMES,
    DEFAULT_WIQL_FIELDS,
    DEFAULT_WIQL_COLUMN_NAMES,
)


class TestRepoConfig:
    """Test RepoConfig class with format detection."""

    def test_columns_returns_list_format(self):
        """Test that columns property handles YAML list format."""
        data = {"columns": ["id", "name", "url"]}
        config = RepoConfig(data)
        assert config.columns == ["id", "name", "url"]

    def test_columns_returns_legacy_string_format(self):
        """Test that columns property handles legacy comma-separated string format."""
        data = {"columns": "id,name,url"}
        config = RepoConfig(data)
        assert config.columns == ["id", "name", "url"]

    def test_columns_returns_defaults_when_empty(self):
        """Test that columns property returns defaults when not set."""
        data = {}
        config = RepoConfig(data)
        assert config.columns == list(DEFAULT_REPO_FIELDS)

    def test_columns_strips_whitespace_from_legacy_strings(self):
        """Test that columns property strips whitespace from legacy strings."""
        data = {"columns": "id, name, url"}
        config = RepoConfig(data)
        assert config.columns == ["id", "name", "url"]

    def test_column_names_returns_list_format(self):
        """Test that column_names property handles YAML list format."""
        data = {
            "columns": ["id", "name"],
            "column-names": ["ID", "Name"]
        }
        config = RepoConfig(data)
        assert config.column_names == ["ID", "Name"]

    def test_column_names_returns_legacy_string_format(self):
        """Test that column_names property handles legacy comma-separated string format."""
        data = {
            "columns": "id,name",
            "column-names": "ID,Name"
        }
        config = RepoConfig(data)
        assert config.column_names == ["ID", "Name"]

    def test_column_names_returns_defaults_when_empty(self):
        """Test that column_names property returns defaults when not set."""
        data = {}
        config = RepoConfig(data)
        assert config.column_names == list(DEFAULT_REPO_COLUMN_NAMES)

    def test_column_names_uses_columns_when_only_columns_set(self):
        """Test that column_names uses column names when only columns are set."""
        data = {"columns": ["id", "name", "url"]}
        config = RepoConfig(data)
        assert config.column_names == ["id", "name", "url"]


class TestBuildConfig:
    """Test BuildConfig class with format detection."""

    def test_columns_returns_list_format(self):
        """Test that columns property handles YAML list format."""
        data = {"columns": ["id", "build_number", "status"]}
        config = BuildConfig(data)
        assert config.columns == ["id", "build_number", "status"]

    def test_columns_returns_legacy_string_format(self):
        """Test that columns property handles legacy comma-separated string format."""
        data = {"columns": "id,build_number,status"}
        config = BuildConfig(data)
        assert config.columns == ["id", "build_number", "status"]

    def test_columns_returns_defaults_when_empty(self):
        """Test that columns property returns defaults when not set."""
        data = {}
        config = BuildConfig(data)
        assert config.columns == list(DEFAULT_BUILD_FIELDS)

    def test_column_names_returns_list_format(self):
        """Test that column_names property handles YAML list format."""
        data = {
            "columns": ["id", "build_number"],
            "column-names": ["Build ID", "Number"]
        }
        config = BuildConfig(data)
        assert config.column_names == ["Build ID", "Number"]

    def test_column_names_returns_legacy_string_format(self):
        """Test that column_names property handles legacy comma-separated string format."""
        data = {
            "columns": "id,build_number",
            "column-names": "Build ID,Number"
        }
        config = BuildConfig(data)
        assert config.column_names == ["Build ID", "Number"]


class TestWiqlConfig:
    """Test WiqlConfig class with format detection."""

    def test_columns_returns_list_format(self):
        """Test that columns property handles YAML list format."""
        data = {"columns": ["id", "title", "type"]}
        config = WiqlConfig(data)
        assert config.columns == ["id", "title", "type"]

    def test_columns_returns_legacy_string_format(self):
        """Test that columns property handles legacy comma-separated string format."""
        data = {"columns": "id,title,type"}
        config = WiqlConfig(data)
        assert config.columns == ["id", "title", "type"]

    def test_columns_returns_defaults_when_empty(self):
        """Test that columns property returns defaults when not set."""
        data = {}
        config = WiqlConfig(data)
        assert config.columns == list(DEFAULT_WIQL_FIELDS)

    def test_column_names_returns_list_format(self):
        """Test that column_names property handles YAML list format."""
        data = {
            "columns": ["id", "title"],
            "column-names": ["ID", "Title"]
        }
        config = WiqlConfig(data)
        assert config.column_names == ["ID", "Title"]

    def test_column_names_returns_legacy_string_format(self):
        """Test that column_names property handles legacy comma-separated string format."""
        data = {
            "columns": "id,title",
            "column-names": "ID,Title"
        }
        config = WiqlConfig(data)
        assert config.column_names == ["ID", "Title"]


class TestGetDefaultConfig:
    """Test get_default_config returns lists instead of comma-separated strings."""

    def test_default_config_returns_lists(self):
        """Test that get_default_config returns lists for columns and column-names."""
        config = get_default_config()

        # Check repo section
        assert isinstance(config["repo"]["columns"], list)
        assert config["repo"]["columns"] == list(DEFAULT_REPO_FIELDS)
        assert isinstance(config["repo"]["column-names"], list)
        assert config["repo"]["column-names"] == list(DEFAULT_REPO_COLUMN_NAMES)

        # Check build section
        assert isinstance(config["build"]["columns"], list)
        assert config["build"]["columns"] == list(DEFAULT_BUILD_FIELDS)
        assert isinstance(config["build"]["column-names"], list)
        assert config["build"]["column-names"] == list(DEFAULT_BUILD_COLUMN_NAMES)

        # Check wiql section
        assert isinstance(config["wiql"]["columns"], list)
        assert config["wiql"]["columns"] == list(DEFAULT_WIQL_FIELDS)
        assert isinstance(config["wiql"]["column-names"], list)
        assert config["wiql"]["column-names"] == list(DEFAULT_WIQL_COLUMN_NAMES)

    def test_default_config_preserves_open_flags(self):
        """Test that get_default_config preserves open flags as booleans."""
        config = get_default_config()

        assert config["repo"]["open"] is True
        assert config["build"]["open"] is True
        assert config["wiql"]["open"] is True

    def test_default_config_preserves_top_values(self):
        """Test that get_default_config preserves top values as integers."""
        config = get_default_config()

        assert config["build"]["top"] == 50
        assert config["wiql"]["top"] == 50
