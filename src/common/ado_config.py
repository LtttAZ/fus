"""ADO configuration management."""

import os
import yaml
import typer
from pathlib import Path
from platformdirs import user_config_dir


# Default fields and column names for repo list
DEFAULT_REPO_FIELDS = ["id", "name"]
DEFAULT_REPO_COLUMN_NAMES = ["repo_id", "repo_name"]


def get_config_path() -> Path:
    """Get the path to the ado.yaml config file.

    Uses ~/.fus/ directory in user's home directory for cross-platform consistency.
    """
    config_dir = Path.home() / ".fus"
    return config_dir / "ado.yaml"


DEFAULT_BUILD_FIELDS = ["id", "build_number", "status", "result", "definition.name", "source_branch", "queue_time", "finish_time"]
DEFAULT_BUILD_COLUMN_NAMES = ["Build ID", "Number", "Status", "Result", "Pipeline", "Branch", "Queued", "Finished"]
DEFAULT_BUILD_TOP = 50

DEFAULT_WIQL_FIELDS = ["id", "title", "type", "state", "assigned_to"]
DEFAULT_WIQL_COLUMN_NAMES = ["ID", "Title", "Type", "State", "Assigned"]
DEFAULT_WIQL_TOP = 50


def get_default_config() -> dict:
    """Return default config dict (only keys that have defaults)."""
    return {
        "server": "https://dev.azure.com",
        "repo": {
            "columns": list(DEFAULT_REPO_FIELDS),
            "column-names": list(DEFAULT_REPO_COLUMN_NAMES),
            "open": True,
        },
        "build": {
            "columns": list(DEFAULT_BUILD_FIELDS),
            "column-names": list(DEFAULT_BUILD_COLUMN_NAMES),
            "open": True,
            "top": DEFAULT_BUILD_TOP,
        },
        "wiql": {
            "columns": list(DEFAULT_WIQL_FIELDS),
            "column-names": list(DEFAULT_WIQL_COLUMN_NAMES),
            "open": True,
            "top": DEFAULT_WIQL_TOP,
        }
    }

def read_config(config_path: Path) -> dict:
    """Read and parse the YAML config file."""
    if not config_path.exists():
        return {}

    with open(config_path, 'r') as f:
        content = yaml.safe_load(f)
        return content if content is not None else {}


def _convert_strings_to_lists(config: dict) -> None:
    """Convert legacy comma-separated string values to YAML lists.

    Modifies config in-place to migrate old string formats to list formats
    for columns and column-names fields.
    """
    sections = ["repo", "build", "wiql"]
    list_fields = ["columns", "column-names"]

    for section in sections:
        if section in config and isinstance(config[section], dict):
            for field in list_fields:
                value = config[section].get(field)
                if isinstance(value, str):
                    # Convert comma-separated string to list
                    config[section][field] = [item.strip() for item in value.split(",")]


def write_config(config_path: Path, config: dict) -> None:
    """Write config dictionary to YAML file.

    Automatically migrates legacy comma-separated string values to YAML lists.
    """
    # Ensure config directory exists
    try:
        config_path.parent.mkdir(parents=True, exist_ok=True)
    except PermissionError:
        typer.echo(f"Error: Cannot create config directory at {config_path.parent}. Check permissions.")
        raise typer.Exit(code=1)

    # Convert legacy string formats to lists before writing
    _convert_strings_to_lists(config)

    try:
        with open(config_path, 'w') as f:
            yaml.dump(config, f)
    except PermissionError:
        typer.echo(f"Error: Cannot write config file at {config_path}. Check permissions.")
        raise typer.Exit(code=1)


class RepoConfig:
    """Repository-specific configuration."""

    def __init__(self, repo_data: dict):
        """
        Initialize repo config.

        Args:
            repo_data: Dictionary containing repo-specific config
        """
        self._data = repo_data

    @property
    def columns(self) -> list[str]:
        """Get configured columns for repo list, returns defaults if not set.

        Supports both YAML list format and legacy comma-separated string format.
        """
        value = self._data.get("columns")
        if not value:
            return list(DEFAULT_REPO_FIELDS)  # Return copy to avoid mutation
        # Handle both YAML list and legacy comma-separated string
        if isinstance(value, list):
            return value
        return [f.strip() for f in value.split(",")]

    @property
    def column_names(self) -> list[str]:
        """Get configured column names for repo list, returns defaults if not set. Raises error if count mismatches columns.

        Supports both YAML list format and legacy comma-separated string format.
        """
        value = self._data.get("column-names")
        columns = self.columns

        if not value:
            # If columns are also default, use DEFAULT_REPO_COLUMN_NAMES; otherwise use field names
            if self._data.get("columns") is None:
                return list(DEFAULT_REPO_COLUMN_NAMES)
            return list(columns)

        # Handle both YAML list and legacy comma-separated string
        if isinstance(value, list):
            names = value
        else:
            names = [n.strip() for n in value.split(",")]

        if len(names) != len(columns):
            typer.echo(
                f"Error: Number of column names ({len(names)}) doesn't match "
                f"number of columns ({len(columns)})."
            )
            raise typer.Exit(code=1)
        return names

    @property
    def open(self) -> bool:
        """Get whether to prompt to open a repository after listing, defaults to True."""
        value = self._data.get("open")
        if value is None:
            return True
        return bool(value)


class BuildConfig:
    """Build-specific configuration."""

    def __init__(self, build_data: dict):
        """
        Initialize build config.

        Args:
            build_data: Dictionary containing build-specific config
        """
        self._data = build_data

    @property
    def columns(self) -> list[str]:
        """Get configured columns for build list, returns defaults if not set.

        Supports both YAML list format and legacy comma-separated string format.
        """
        value = self._data.get("columns")
        if not value:
            return list(DEFAULT_BUILD_FIELDS)  # Return copy to avoid mutation
        # Handle both YAML list and legacy comma-separated string
        if isinstance(value, list):
            return value
        return [f.strip() for f in value.split(",")]

    @property
    def column_names(self) -> list[str]:
        """Get configured column names for build list, returns defaults if not set. Raises error if count mismatches columns.

        Supports both YAML list format and legacy comma-separated string format.
        """
        value = self._data.get("column-names")
        columns = self.columns

        if not value:
            # If columns are also default, use DEFAULT_BUILD_COLUMN_NAMES; otherwise use field names
            if self._data.get("columns") is None:
                return list(DEFAULT_BUILD_COLUMN_NAMES)
            return list(columns)

        # Handle both YAML list and legacy comma-separated string
        if isinstance(value, list):
            names = value
        else:
            names = [n.strip() for n in value.split(",")]

        if len(names) != len(columns):
            typer.echo(
                f"Error: Number of column names ({len(names)}) doesn't match "
                f"number of columns ({len(columns)})."
            )
            raise typer.Exit(code=1)
        return names

    @property
    def open(self) -> bool:
        """Get whether to prompt to open a build after listing, defaults to True."""
        value = self._data.get("open")
        if value is None:
            return True
        return bool(value)

    @property
    def top(self) -> int:
        """Get maximum builds to return, defaults to 50."""
        return int(self._data.get("top", DEFAULT_BUILD_TOP))


class WiqlConfig:
    """WIQL query-specific configuration."""

    def __init__(self, wiql_data: dict):
        """
        Initialize WIQL config.

        Args:
            wiql_data: Dictionary containing WIQL-specific config
        """
        self._data = wiql_data

    @property
    def columns(self) -> list[str]:
        """Get configured columns for WIQL query results, returns defaults if not set.

        Supports both YAML list format and legacy comma-separated string format.
        """
        value = self._data.get("columns")
        if not value:
            return list(DEFAULT_WIQL_FIELDS)  # Return copy to avoid mutation
        # Handle both YAML list and legacy comma-separated string
        if isinstance(value, list):
            return value
        return [f.strip() for f in value.split(",")]

    @property
    def column_names(self) -> list[str]:
        """Get configured column names for WIQL query results, returns defaults if not set. Raises error if count mismatches columns.

        Supports both YAML list format and legacy comma-separated string format.
        """
        value = self._data.get("column-names")
        columns = self.columns

        if not value:
            # If columns are also default, use DEFAULT_WIQL_COLUMN_NAMES; otherwise use field names
            if self._data.get("columns") is None:
                return list(DEFAULT_WIQL_COLUMN_NAMES)
            return list(columns)

        # Handle both YAML list and legacy comma-separated string
        if isinstance(value, list):
            names = value
        else:
            names = [n.strip() for n in value.split(",")]

        if len(names) != len(columns):
            typer.echo(
                f"Error: Number of column names ({len(names)}) doesn't match "
                f"number of columns ({len(columns)})."
            )
            raise typer.Exit(code=1)
        return names

    @property
    def open(self) -> bool:
        """Get whether to prompt to open a work item after query execution, defaults to True."""
        value = self._data.get("open")
        if value is None:
            return True
        return bool(value)

    @property
    def top(self) -> int:
        """Get maximum work items to return from WIQL query, defaults to 50."""
        return int(self._data.get("top", DEFAULT_WIQL_TOP))


class AdoConfig:
    """ADO configuration with validation and error handling."""

    def __init__(self):
        """Load configuration from file."""
        self.config_path = get_config_path()
        self._data = read_config(self.config_path)
        self._repo_config = None
        self._build_config = None
        self._wiql_config = None

    @property
    def server(self) -> str:
        """Get server URL, defaults to Azure DevOps cloud."""
        return self._data.get("server", "https://dev.azure.com")

    @property
    def org(self) -> str:
        """Get organization name, exits with error if not configured."""
        value = self._data.get("org")
        if not value:
            typer.echo("Error: Organization not configured. Use 'ado config set --org <org>' to set it.")
            raise typer.Exit(code=1)
        return value

    @property
    def project(self) -> str:
        """Get project name, exits with error if not configured."""
        value = self._data.get("project")
        if not value:
            typer.echo("Error: Project not configured. Use 'ado config set --project <project>' to set it.")
            raise typer.Exit(code=1)
        return value

    @property
    def pat(self) -> str:
        """Get Personal Access Token from environment variable, exits with error if not set."""
        value = os.getenv("ADO_PAT")
        if not value:
            typer.echo("Error: ADO_PAT environment variable not set.")
            typer.echo("Set it with: export ADO_PAT='your-personal-access-token'")
            raise typer.Exit(code=1)
        return value

    @property
    def repo(self) -> RepoConfig:
        """Get repository-specific configuration."""
        if self._repo_config is None:
            repo_data = self._data.get("repo", {})
            self._repo_config = RepoConfig(repo_data)
        return self._repo_config

    @property
    def build(self) -> BuildConfig:
        """Get build-specific configuration."""
        if self._build_config is None:
            build_data = self._data.get("build", {})
            self._build_config = BuildConfig(build_data)
        return self._build_config

    @property
    def wiql(self) -> WiqlConfig:
        """Get WIQL query-specific configuration."""
        if self._wiql_config is None:
            wiql_data = self._data.get("wiql", {})
            self._wiql_config = WiqlConfig(wiql_data)
        return self._wiql_config
