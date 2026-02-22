"""Integration tests for config command refactor.

Tests that verify:
- Global config only accepts --project, --org, --server
- Old-style options show helpful error messages
- Repo config saves to repo: section
- Build config saves to build: section
- WIQL config saves to wiql: section
- Config file preservation (existing values not modified)
- Validation errors
"""

import pytest
import tempfile
import yaml
from pathlib import Path
from typer.testing import CliRunner
from src.cli.ado import app

runner = CliRunner()


@pytest.fixture
def temp_config_dir(monkeypatch):
    """Create a temporary config directory for isolation."""
    with tempfile.TemporaryDirectory() as tmpdir:
        config_dir = Path(tmpdir) / "fus"
        config_dir.mkdir(parents=True, exist_ok=True)

        # Monkeypatch the config path functions
        import src.common.ado_config
        original_get_config_path = src.common.ado_config.get_config_path
        original_user_config_dir = src.common.ado_config.user_config_dir

        def mock_get_config_path():
            return config_dir / "ado.yaml"

        def mock_user_config_dir(app_name):
            return config_dir

        monkeypatch.setattr(src.common.ado_config, "get_config_path", mock_get_config_path)
        monkeypatch.setattr(src.common.ado_config, "user_config_dir", mock_user_config_dir)

        yield config_dir


@pytest.fixture
def config_file(temp_config_dir):
    """Create a config file with existing values."""
    config_path = temp_config_dir / "ado.yaml"
    config = {
        "org": "existing-org",
        "project": "existing-project",
        "server": "https://existing.server.com",
        "repo": {
            "columns": "id,name",
            "column-names": "ID,Name",
            "open": True
        },
        "build": {
            "columns": "id,build_number",
            "column-names": "ID,Number",
            "open": True,
            "top": 50
        },
        "wiql": {
            "columns": "id,title",
            "column-names": "ID,Title",
            "open": True,
            "top": 50
        }
    }
    config_path.write_text(yaml.dump(config))
    return config_path


class TestGlobalConfig:
    """Tests for simplified global config (ado config set)."""

    def test_config_set_org(self, temp_config_dir):
        """Test setting organization."""
        result = runner.invoke(app, ["config", "set", "--org", "myorg"])
        assert result.exit_code == 0
        assert "org=myorg" in result.output

        config_path = temp_config_dir / "ado.yaml"
        config = yaml.safe_load(config_path.read_text())
        assert config["org"] == "myorg"

    def test_config_set_project(self, temp_config_dir):
        """Test setting project."""
        result = runner.invoke(app, ["config", "set", "--project", "myproject"])
        assert result.exit_code == 0
        assert "project=myproject" in result.output

        config_path = temp_config_dir / "ado.yaml"
        config = yaml.safe_load(config_path.read_text())
        assert config["project"] == "myproject"

    def test_config_set_server(self, temp_config_dir):
        """Test setting server."""
        result = runner.invoke(app, ["config", "set", "--server", "https://ado.mycompany.com"])
        assert result.exit_code == 0
        assert "server=https://ado.mycompany.com" in result.output

        config_path = temp_config_dir / "ado.yaml"
        config = yaml.safe_load(config_path.read_text())
        assert config["server"] == "https://ado.mycompany.com"

    def test_config_set_multiple(self, temp_config_dir):
        """Test setting multiple global options at once."""
        result = runner.invoke(app, ["config", "set", "--org", "myorg", "--project", "myproject"])
        assert result.exit_code == 0
        assert "org=myorg" in result.output
        assert "project=myproject" in result.output

    def test_config_set_no_options(self, temp_config_dir):
        """Test that config set requires at least one option."""
        result = runner.invoke(app, ["config", "set"])
        assert result.exit_code == 1
        assert "At least one" in result.output


class TestOldOptionsErrorMessages:
    """Tests that old-style options show helpful error messages."""

    def test_config_set_repo_columns_rejected(self, temp_config_dir):
        """Test that --repo.columns shows helpful error."""
        result = runner.invoke(app, ["config", "set", "--repo.columns", "id,name"])
        assert result.exit_code == 1
        assert "--repo.columns is no longer supported" in result.output
        assert "ado repo config --columns" in result.output

    def test_config_set_repo_column_names_rejected(self, temp_config_dir):
        """Test that --repo.column-names shows helpful error."""
        result = runner.invoke(app, ["config", "set", "--repo.column-names", "ID,Name"])
        assert result.exit_code == 1
        assert "--repo.column-names is no longer supported" in result.output
        assert "ado repo config --column-names" in result.output

    def test_config_set_repo_open_rejected(self, temp_config_dir):
        """Test that --repo.open shows helpful error."""
        result = runner.invoke(app, ["config", "set", "--repo.open", "false"])
        assert result.exit_code == 1
        assert "--repo.open is no longer supported" in result.output
        assert "ado repo config --open" in result.output

    def test_config_set_build_columns_rejected(self, temp_config_dir):
        """Test that --build.columns shows helpful error."""
        result = runner.invoke(app, ["config", "set", "--build.columns", "id,build_number"])
        assert result.exit_code == 1
        assert "--build.columns is no longer supported" in result.output
        assert "ado build config --columns" in result.output

    def test_config_set_build_column_names_rejected(self, temp_config_dir):
        """Test that --build.column-names shows helpful error."""
        result = runner.invoke(app, ["config", "set", "--build.column-names", "ID,Number"])
        assert result.exit_code == 1
        assert "--build.column-names is no longer supported" in result.output
        assert "ado build config --column-names" in result.output

    def test_config_set_build_open_rejected(self, temp_config_dir):
        """Test that --build.open shows helpful error."""
        result = runner.invoke(app, ["config", "set", "--build.open", "false"])
        assert result.exit_code == 1
        assert "--build.open is no longer supported" in result.output
        assert "ado build config --open" in result.output

    def test_config_set_build_top_rejected(self, temp_config_dir):
        """Test that --build.top shows helpful error."""
        result = runner.invoke(app, ["config", "set", "--build.top", "25"])
        assert result.exit_code == 1
        assert "--build.top is no longer supported" in result.output
        assert "ado build config --top" in result.output

    def test_config_set_wiql_columns_rejected(self, temp_config_dir):
        """Test that --wiql.columns shows helpful error."""
        result = runner.invoke(app, ["config", "set", "--wiql.columns", "id,title"])
        assert result.exit_code == 1
        assert "--wiql.columns is no longer supported" in result.output
        assert "ado wiql config --columns" in result.output

    def test_config_set_wiql_column_names_rejected(self, temp_config_dir):
        """Test that --wiql.column-names shows helpful error."""
        result = runner.invoke(app, ["config", "set", "--wiql.column-names", "ID,Title"])
        assert result.exit_code == 1
        assert "--wiql.column-names is no longer supported" in result.output
        assert "ado wiql config --column-names" in result.output

    def test_config_set_wiql_open_rejected(self, temp_config_dir):
        """Test that --wiql.open shows helpful error."""
        result = runner.invoke(app, ["config", "set", "--wiql.open", "false"])
        assert result.exit_code == 1
        assert "--wiql.open is no longer supported" in result.output
        assert "ado wiql config --open" in result.output

    def test_config_set_wiql_top_rejected(self, temp_config_dir):
        """Test that --wiql.top shows helpful error."""
        result = runner.invoke(app, ["config", "set", "--wiql.top", "100"])
        assert result.exit_code == 1
        assert "--wiql.top is no longer supported" in result.output
        assert "ado wiql config --top" in result.output


class TestRepoConfig:
    """Tests for ado repo config command."""

    def test_repo_config_columns(self, temp_config_dir):
        """Test setting repo columns with multiple --columns options."""
        result = runner.invoke(app, ["repo", "config", "--columns", "id", "--columns", "name", "--columns", "web_url"])
        assert result.exit_code == 0
        assert "repo.columns=['id', 'name', 'web_url']" in result.output

        config_path = temp_config_dir / "ado.yaml"
        config = yaml.safe_load(config_path.read_text())
        assert config["repo"]["columns"] == ["id", "name", "web_url"]

    def test_repo_config_column_names(self, temp_config_dir):
        """Test setting repo column names with multiple --column-names options."""
        result = runner.invoke(app, ["repo", "config", "--column-names", "ID", "--column-names", "Name", "--column-names", "URL"])
        assert result.exit_code == 0
        assert "repo.column-names=['ID', 'Name', 'URL']" in result.output

        config_path = temp_config_dir / "ado.yaml"
        config = yaml.safe_load(config_path.read_text())
        assert config["repo"]["column-names"] == ["ID", "Name", "URL"]

    def test_repo_config_open(self, temp_config_dir):
        """Test setting repo open flag."""
        result = runner.invoke(app, ["repo", "config", "--open", "false"])
        assert result.exit_code == 0

        config_path = temp_config_dir / "ado.yaml"
        config = yaml.safe_load(config_path.read_text())
        assert config["repo"]["open"] == False

    def test_repo_config_multiple(self, temp_config_dir):
        """Test setting multiple repo config options."""
        result = runner.invoke(app, [
            "repo", "config",
            "--columns", "id", "--columns", "name",
            "--column-names", "ID", "--column-names", "Name",
            "--open", "true"
        ])
        assert result.exit_code == 0

        config_path = temp_config_dir / "ado.yaml"
        config = yaml.safe_load(config_path.read_text())
        assert config["repo"]["columns"] == ["id", "name"]
        assert config["repo"]["column-names"] == ["ID", "Name"]
        assert config["repo"]["open"] == True

    def test_repo_config_column_count_mismatch(self, temp_config_dir):
        """Test validation when columns and column-names counts don't match."""
        result = runner.invoke(app, [
            "repo", "config",
            "--columns", "id", "--columns", "name", "--columns", "web_url",
            "--column-names", "ID", "--column-names", "Name"
        ])
        assert result.exit_code == 1
        assert "column" in result.output.lower()

    def test_repo_config_open_invalid(self, temp_config_dir):
        """Test validation for invalid open value."""
        result = runner.invoke(app, ["repo", "config", "--open", "yes"])
        assert result.exit_code == 1
        assert "'true' or 'false'" in result.output.lower()


class TestBuildConfig:
    """Tests for ado build config command."""

    def test_build_config_columns(self, temp_config_dir):
        """Test setting build columns with multiple --columns options."""
        result = runner.invoke(app, ["build", "config", "--columns", "id", "--columns", "build_number", "--columns", "status"])
        assert result.exit_code == 0
        assert "build.columns=['id', 'build_number', 'status']" in result.output

        config_path = temp_config_dir / "ado.yaml"
        config = yaml.safe_load(config_path.read_text())
        assert config["build"]["columns"] == ["id", "build_number", "status"]

    def test_build_config_column_names(self, temp_config_dir):
        """Test setting build column names with multiple --column-names options."""
        result = runner.invoke(app, ["build", "config", "--column-names", "ID", "--column-names", "Number", "--column-names", "Status"])
        assert result.exit_code == 0

        config_path = temp_config_dir / "ado.yaml"
        config = yaml.safe_load(config_path.read_text())
        assert config["build"]["column-names"] == ["ID", "Number", "Status"]

    def test_build_config_open(self, temp_config_dir):
        """Test setting build open flag."""
        result = runner.invoke(app, ["build", "config", "--open", "false"])
        assert result.exit_code == 0

        config_path = temp_config_dir / "ado.yaml"
        config = yaml.safe_load(config_path.read_text())
        assert config["build"]["open"] == False

    def test_build_config_top(self, temp_config_dir):
        """Test setting build top."""
        result = runner.invoke(app, ["build", "config", "--top", "25"])
        assert result.exit_code == 0
        assert "build.top=25" in result.output

        config_path = temp_config_dir / "ado.yaml"
        config = yaml.safe_load(config_path.read_text())
        assert config["build"]["top"] == 25

    def test_build_config_top_invalid(self, temp_config_dir):
        """Test validation for invalid top value."""
        result = runner.invoke(app, ["build", "config", "--top", "0"])
        assert result.exit_code == 1
        assert "positive integer" in result.output.lower()

        # Typer returns exit code 2 for invalid integer type
        result = runner.invoke(app, ["build", "config", "--top", "abc"])
        assert result.exit_code == 2


class TestWiqlConfig:
    """Tests for ado wiql config command."""

    def test_wiql_config_columns(self, temp_config_dir):
        """Test setting wiql columns with multiple --columns options."""
        result = runner.invoke(app, ["wiql", "config", "--columns", "id", "--columns", "title", "--columns", "state"])
        assert result.exit_code == 0
        assert "wiql.columns=['id', 'title', 'state']" in result.output

        config_path = temp_config_dir / "ado.yaml"
        config = yaml.safe_load(config_path.read_text())
        assert config["wiql"]["columns"] == ["id", "title", "state"]

    def test_wiql_config_column_names(self, temp_config_dir):
        """Test setting wiql column names with multiple --column-names options."""
        result = runner.invoke(app, ["wiql", "config", "--column-names", "ID", "--column-names", "Title", "--column-names", "State"])
        assert result.exit_code == 0

        config_path = temp_config_dir / "ado.yaml"
        config = yaml.safe_load(config_path.read_text())
        assert config["wiql"]["column-names"] == ["ID", "Title", "State"]

    def test_wiql_config_open(self, temp_config_dir):
        """Test setting wiql open flag."""
        result = runner.invoke(app, ["wiql", "config", "--open", "false"])
        assert result.exit_code == 0

        config_path = temp_config_dir / "ado.yaml"
        config = yaml.safe_load(config_path.read_text())
        assert config["wiql"]["open"] == False

    def test_wiql_config_top(self, temp_config_dir):
        """Test setting wiql top."""
        result = runner.invoke(app, ["wiql", "config", "--top", "100"])
        assert result.exit_code == 0
        assert "wiql.top=100" in result.output

        config_path = temp_config_dir / "ado.yaml"
        config = yaml.safe_load(config_path.read_text())
        assert config["wiql"]["top"] == 100

    def test_wiql_config_top_invalid(self, temp_config_dir):
        """Test validation for invalid top value."""
        result = runner.invoke(app, ["wiql", "config", "--top", "0"])
        assert result.exit_code == 1
        assert "positive integer" in result.output.lower()


class TestConfigPreservation:
    """Tests that existing config values are preserved."""

    def test_global_config_does_not_modify_repo_config(self, config_file):
        """Test that 'ado config set' doesn't modify repo settings."""
        result = runner.invoke(app, ["config", "set", "--org", "new-org"])
        assert result.exit_code == 0

        config = yaml.safe_load(config_file.read_text())
        assert config["org"] == "new-org"
        # Existing values should be preserved
        assert config["repo"]["columns"] == ["id", "name"]
        assert config["repo"]["column-names"] == ["ID", "Name"]
        assert config["build"]["top"] == 50

    def test_repo_config_preserves_other_sections(self, config_file):
        """Test that 'ado repo config' preserves build and wiql settings."""
        result = runner.invoke(app, ["repo", "config", "--columns", "new", "--columns", "columns"])
        assert result.exit_code == 0

        config = yaml.safe_load(config_file.read_text())
        # Repo should be updated
        assert config["repo"]["columns"] == ["new", "columns"]
        # Column names should be preserved
        assert config["repo"]["column-names"] == ["ID", "Name"]
        # Build and wiql should be preserved
        assert config["build"]["columns"] == ["id", "build_number"]
        assert config["wiql"]["columns"] == ["id", "title"]

    def test_build_config_preserves_other_sections(self, config_file):
        """Test that 'ado build config' preserves repo and wiql settings."""
        result = runner.invoke(app, ["build", "config", "--top", "25"])
        assert result.exit_code == 0

        config = yaml.safe_load(config_file.read_text())
        # Build should be updated
        assert config["build"]["top"] == 25
        # Repo and wiql should be preserved
        assert config["repo"]["columns"] == ["id", "name"]
        assert config["wiql"]["columns"] == ["id", "title"]

    def test_wiql_config_preserves_other_sections(self, config_file):
        """Test that 'ado wiql config' preserves repo and build settings."""
        result = runner.invoke(app, ["wiql", "config", "--top", "75"])
        assert result.exit_code == 0

        config = yaml.safe_load(config_file.read_text())
        # Wiql should be updated
        assert config["wiql"]["top"] == 75
        # Repo and build should be preserved
        assert config["repo"]["columns"] == ["id", "name"]
        assert config["build"]["top"] == 50
