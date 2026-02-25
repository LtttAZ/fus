"""ADO (Azure DevOps) CLI tool."""

import re
import typer
import uuid
import webbrowser
import fnmatch
from typing import Optional, List
from pathlib import Path
from rich.console import Console
from rich.table import Table
from src.common.ado_config import get_config_path, read_config, write_config, AdoConfig, get_default_config
from src.common.git_utils import is_git_repository, get_remote_url, get_current_branch
from src.common.ado_utils import parse_ado_remote_url, build_ado_repo_url, build_ado_workitem_url, build_ado_build_url, get_nested_value
from src.common import ado_wiql_store
from src.common import ado_project_db

app = typer.Typer(help="Azure DevOps CLI tool")
config_app = typer.Typer(help="Manage configuration")
app.add_typer(config_app, name="config")

repo_app = typer.Typer(help="Repository commands")
app.add_typer(repo_app, name="repo")

workitem_app = typer.Typer(help="Work item commands")
app.add_typer(workitem_app, name="workitem")
app.add_typer(workitem_app, name="wi")

build_app = typer.Typer(help="Build commands")
app.add_typer(build_app, name="build")

wiql_app = typer.Typer(help="WIQL query commands")
app.add_typer(wiql_app, name="wiql")

project_app = typer.Typer(help="Project management commands")
app.add_typer(project_app, name="project")


def set_nested_value(config: dict, key: str, value: str) -> None:
    """Set a nested value using dot notation."""
    parts = key.split(".")
    current = config

    # Navigate/create nested structure
    for part in parts[:-1]:
        if part not in current:
            current[part] = {}
        elif not isinstance(current[part], dict):
            # Overwrite non-dict value with dict
            current[part] = {}
        current = current[part]

    # Set the final value
    current[parts[-1]] = value


def update_config_and_save(updates: dict) -> str:
    """Update config with nested values and save to file.

    Args:
        updates: Dictionary of key-value pairs to update.
                 Keys can use dot notation (e.g., "repo.columns").

    Returns:
        String representation of saved updates for display.
    """
    config_path = get_config_path()
    existing_config = read_config(config_path)

    # Process updates
    for key, value in updates.items():
        if "." in key:
            set_nested_value(existing_config, key, value)
        else:
            existing_config[key] = value

    # Write updated config
    write_config(config_path, existing_config)

    # Return updates string for display
    return ", ".join(f"{key}={value}" for key, value in updates.items())


@config_app.command("init")
def config_init() -> None:
    """Initialize configuration file with default values."""
    config_path = get_config_path()

    # Check if config already exists
    if config_path.exists():
        typer.echo(f"Error: Configuration file already exists at: {config_path}")
        typer.echo("Use 'ado config set' to update configuration.")
        raise typer.Exit(code=1)

    # Create config with default values
    config = get_default_config()

    # Write config file
    write_config(config_path, config)

    # Display success message
    typer.echo(f"Configuration initialized at: {config_path}")


@config_app.command("set")
def config_set(
    project: Optional[str] = typer.Option(None, "--project", help="Azure DevOps project name"),
    org: Optional[str] = typer.Option(None, "--org", help="Azure DevOps organization name"),
    server: Optional[str] = typer.Option(None, "--server", help="Azure DevOps server URL"),
    repo_columns: Optional[str] = typer.Option(None, "--repo.columns", hidden=True),
    repo_column_names: Optional[str] = typer.Option(None, "--repo.column-names", hidden=True),
    repo_open: Optional[str] = typer.Option(None, "--repo.open", hidden=True),
    build_columns: Optional[str] = typer.Option(None, "--build.columns", hidden=True),
    build_column_names: Optional[str] = typer.Option(None, "--build.column-names", hidden=True),
    build_open: Optional[str] = typer.Option(None, "--build.open", hidden=True),
    build_top: Optional[str] = typer.Option(None, "--build.top", hidden=True),
    wiql_columns: Optional[str] = typer.Option(None, "--wiql.columns", hidden=True),
    wiql_column_names: Optional[str] = typer.Option(None, "--wiql.column-names", hidden=True),
    wiql_open: Optional[str] = typer.Option(None, "--wiql.open", hidden=True),
    wiql_top: Optional[str] = typer.Option(None, "--wiql.top", hidden=True),
) -> None:
    """Set global configuration values (org, project, server).

    For domain-specific settings, use:
    - 'ado repo config' for repository display settings
    - 'ado build config' for build display settings
    - 'ado wiql config' for WIQL query display settings
    """
    # Check for old-style options and show helpful error messages
    old_options = [
        ("--repo.columns", repo_columns, "ado repo config --columns"),
        ("--repo.column-names", repo_column_names, "ado repo config --column-names"),
        ("--repo.open", repo_open, "ado repo config --open"),
        ("--build.columns", build_columns, "ado build config --columns"),
        ("--build.column-names", build_column_names, "ado build config --column-names"),
        ("--build.open", build_open, "ado build config --open"),
        ("--build.top", build_top, "ado build config --top"),
        ("--wiql.columns", wiql_columns, "ado wiql config --columns"),
        ("--wiql.column-names", wiql_column_names, "ado wiql config --column-names"),
        ("--wiql.open", wiql_open, "ado wiql config --open"),
        ("--wiql.top", wiql_top, "ado wiql config --top"),
    ]

    for option_name, value, new_command in old_options:
        if value is not None:
            typer.echo(f"Error: {option_name} is no longer supported. Use '{new_command}' instead.")
            raise typer.Exit(code=1)

    # Collect provided options
    updates = {}
    if project is not None:
        updates["project"] = project
    if org is not None:
        updates["org"] = org
    if server is not None:
        updates["server"] = server

    # Check that at least one option was provided
    if not updates:
        typer.echo("At least one configuration option must be provided")
        raise typer.Exit(code=1)

    # Update and save config
    updates_str = update_config_and_save(updates)
    typer.echo(f"Configuration saved: {updates_str}")


@config_app.command("list")
def config_list() -> None:
    """List all configuration values."""
    config_path = get_config_path()
    config = read_config(config_path)

    # Apply default for server
    if "server" not in config:
        config["server"] = "https://dev.azure.com"

    # Sort and display (only scalar values, skip nested dicts like repo and build)
    for key in sorted(config.keys()):
        if not isinstance(config[key], dict):
            typer.echo(f"{key}: {config[key]}")


@repo_app.command("browse")
def repo_browse(
    branch: Optional[str] = typer.Option(None, "--branch", help="Branch to browse"),
) -> None:
    """Open the repository in the default web browser."""
    # Check if in git repository
    if not is_git_repository(Path.cwd()):
        typer.echo("Error: Not in a git repository")
        raise typer.Exit(code=1)

    # Get remote URL
    remote_url = get_remote_url("origin", Path.cwd())
    if remote_url is None:
        typer.echo("Error: No remote 'origin' found")
        raise typer.Exit(code=1)

    # Parse ADO URL
    parsed = parse_ado_remote_url(remote_url)
    if parsed is None:
        typer.echo("Error: Remote URL is not a valid Azure DevOps repository URL")
        raise typer.Exit(code=1)

    server, org, project, repo = parsed

    # Determine branch
    branch_to_use = branch
    if branch_to_use is None:
        branch_to_use = get_current_branch(Path.cwd())

    # Build URL
    url = build_ado_repo_url(server, org, project, repo, branch_to_use)

    # Display and open
    typer.echo(f"Opening: {url}")
    webbrowser.open(url)


@workitem_app.command("browse")
def workitem_browse(
    id: int = typer.Option(..., "--id", help="Work item ID"),
) -> None:
    """Open a work item in the default web browser."""
    config = AdoConfig()
    url = build_ado_workitem_url(config.server, config.org, config.project, id)
    typer.echo(f"Opening: {url}")
    webbrowser.open(url)


@build_app.command("list")
def build_list(
    repo_name: str = typer.Option(..., "--repo-name", help="Repository name"),
    top: Optional[int] = typer.Option(None, "--top", help="Max builds to return (overrides build.top config)"),
) -> None:
    """List recent builds for a repository."""
    from src.common import ado_repo_db
    from src.common.ado_client import AdoClient
    from src.common.ado_exceptions import AdoClientError
    from src.common.ado_utils import build_ado_build_url

    # Look up repo ID from cache
    repo_id = ado_repo_db.get_id_by_name(repo_name)
    if not repo_id:
        typer.echo(f"Error: {repo_name} not found, please run `ado repo list` first.")
        raise typer.Exit(code=1)

    # Get builds
    try:
        config = AdoConfig()
        client = AdoClient(config)
        effective_top = top if top is not None else config.build.top
        builds = client.list_builds(repo_id, top=effective_top)
    except AdoClientError as e:
        typer.echo(f"Error: {e}")
        raise typer.Exit(code=1)

    build_config = config.build
    columns = build_config.columns
    column_names = build_config.column_names

    # Create rich table
    console = Console(width=200)
    table = Table(show_header=True, header_style="bold cyan")

    # Add row ID column first
    table.add_column("#", style="dim", width=4)

    # Add data columns
    for column_name in column_names:
        table.add_column(column_name, no_wrap=True)

    # Add rows
    for idx, build in enumerate(builds, start=1):
        row = [str(idx)]  # Start with row ID
        for col in columns:
            try:
                value = get_nested_value(build, col)
                if value is None:
                    row.append("—")
                elif hasattr(value, "strftime"):
                    row.append(value.strftime("%Y-%m-%d %H:%M"))
                else:
                    row.append(str(value))
            except (AttributeError, KeyError, IndexError):
                row.append("N/A")
        table.add_row(*row)

    console.print(table)

    # Handle --open flag
    if build_config.open and builds:
        selection = typer.prompt(
            "Enter build # to open (or press Enter to skip)",
            default="",
            show_default=False,
        )
        if selection.strip():
            try:
                idx = int(selection.strip()) - 1
                if 0 <= idx < len(builds):
                    url = build_ado_build_url(
                        config.server, config.org, config.project, builds[idx].id
                    )
                    webbrowser.open(url)
                else:
                    typer.echo("Invalid selection.")
            except ValueError:
                typer.echo("Invalid input.")


@build_app.command("config")
def build_config(
    columns: Optional[List[str]] = typer.Option(None, "--columns", help="Build columns to display (can be specified multiple times)"),
    column_names: Optional[List[str]] = typer.Option(None, "--column-names", help="Column display names (can be specified multiple times)"),
    open_flag: Optional[str] = typer.Option(None, "--open", help="Prompt to open a build after listing (true/false)"),
    top: Optional[int] = typer.Option(None, "--top", help="Default maximum builds to return"),
) -> None:
    """Configure build display settings."""
    updates = {}

    # Validate and collect updates
    if columns is not None:
        # Validate empty list
        if len(columns) == 0:
            typer.echo("Error: At least one column is required")
            raise typer.Exit(code=1)
        updates["build.columns"] = columns
    if column_names is not None:
        updates["build.column-names"] = column_names
    if open_flag is not None:
        if open_flag.lower() not in ("true", "false"):
            typer.echo("Error: --open must be 'true' or 'false'")
            raise typer.Exit(code=1)
        updates["build.open"] = open_flag.lower() == "true"
    if top is not None:
        if top < 1:
            typer.echo("Error: --top must be a positive integer")
            raise typer.Exit(code=1)
        updates["build.top"] = top

    # Validate column count match if both provided
    if columns is not None and column_names is not None:
        col_count = len(columns)
        name_count = len(column_names)
        if col_count != name_count:
            typer.echo(f"Error: Column count mismatch: {col_count} columns but {name_count} column names")
            raise typer.Exit(code=1)

    # Check that at least one option was provided
    if not updates:
        typer.echo("At least one configuration option must be provided")
        raise typer.Exit(code=1)

    # Update and save config
    updates_str = update_config_and_save(updates)
    typer.echo(f"Configuration saved: {updates_str}")


@repo_app.command("list")
def repo_list(
    pattern: Optional[str] = typer.Option(None, "--pattern", "--patt", help="Filter repositories by name using glob pattern"),
    open_repo: Optional[bool] = typer.Option(None, "--open", help="Prompt to open a repository in browser after listing (defaults to repo.open config)"),
) -> None:
    """List all repositories in the project."""
    from src.common.ado_client import AdoClient
    from src.common.ado_exceptions import AdoClientError

    from src.common.ado_repo_db import upsert_all

    try:
        client = AdoClient()
        repos = client.list_repos()
        upsert_all(repos)  # Cache repo ID/name mapping for future build queries

        # Apply default for open_repo from config if not specified
        should_open = open_repo if open_repo is not None else client.config.repo.open

        # Apply pattern filter if provided
        if pattern:
            repos = [repo for repo in repos if fnmatch.fnmatch(repo.name, pattern)]

        if not repos:
            config = client.config
            typer.echo(f"No repositories found in project '{config.project}'")
            return

        # Get fields and column names from config (defaults and validation handled in ado_config)
        fields = client.config.repo.columns
        column_names = client.config.repo.column_names

        # Create rich table
        console = Console(width=200)  # Wider console to avoid truncation
        table = Table(show_header=True, header_style="bold cyan")

        # Add row ID column first
        table.add_column("#", style="dim", width=4)

        # Add data columns
        for column_name in column_names:
            table.add_column(column_name, no_wrap=True)

        # Add rows
        for idx, repo in enumerate(repos, start=1):
            row = [str(idx)]  # Start with row ID
            for field in fields:
                try:
                    value = get_nested_value(repo, field)
                    row.append(str(value) if value is not None else "N/A")
                except (AttributeError, KeyError, IndexError) as e:
                    typer.echo(f"Error: Unable to access field '{field}' on repository object")
                    raise typer.Exit(code=1)
            table.add_row(*row)

        console.print(table)

        # Handle --open flag
        if should_open:
            typer.echo("\nEnter repository number to open (or press Ctrl+C to cancel): ", nl=False)
            repo_num_str = input()

            # Validate input is a number
            try:
                repo_num = int(repo_num_str)
            except ValueError:
                typer.echo("Error: Invalid number")
                raise typer.Exit(code=1)

            # Validate range
            if repo_num < 1 or repo_num > len(repos):
                typer.echo(f"Error: Repository number must be between 1 and {len(repos)}")
                raise typer.Exit(code=1)

            # Get selected repo and open in browser
            selected_repo = repos[repo_num - 1]
            url = selected_repo.web_url
            typer.echo(f"Opening: {url}")
            webbrowser.open(url)

    except AdoClientError as e:
        typer.echo(f"Error: {e}")
        raise typer.Exit(code=1)


@repo_app.command("config")
def repo_config(
    columns: Optional[List[str]] = typer.Option(None, "--columns", help="Repo columns to display (can be specified multiple times)"),
    column_names: Optional[List[str]] = typer.Option(None, "--column-names", help="Column display names (can be specified multiple times)"),
    open_flag: Optional[str] = typer.Option(None, "--open", help="Prompt to open a repo after listing (true/false)"),
) -> None:
    """Configure repository display settings."""
    updates = {}

    # Validate and collect updates
    if columns is not None:
        # Validate empty list
        if len(columns) == 0:
            typer.echo("Error: At least one column is required")
            raise typer.Exit(code=1)
        updates["repo.columns"] = columns
    if column_names is not None:
        updates["repo.column-names"] = column_names
    if open_flag is not None:
        if open_flag.lower() not in ("true", "false"):
            typer.echo("Error: --open must be 'true' or 'false'")
            raise typer.Exit(code=1)
        updates["repo.open"] = open_flag.lower() == "true"

    # Validate column count match if both provided
    if columns is not None and column_names is not None:
        col_count = len(columns)
        name_count = len(column_names)
        if col_count != name_count:
            typer.echo(f"Error: Column count mismatch: {col_count} columns but {name_count} column names")
            raise typer.Exit(code=1)

    # Check that at least one option was provided
    if not updates:
        typer.echo("At least one configuration option must be provided")
        raise typer.Exit(code=1)

    # Update and save config
    updates_str = update_config_and_save(updates)
    typer.echo(f"Configuration saved: {updates_str}")


# WIQL Query Commands

ALIAS_PATTERN = re.compile(r'^[a-zA-Z0-9_-]{1,50}$')


@wiql_app.command("config")
def wiql_config(
    columns: Optional[List[str]] = typer.Option(None, "--columns", help="WIQL columns to display (can be specified multiple times)"),
    column_names: Optional[List[str]] = typer.Option(None, "--column-names", help="Column display names (can be specified multiple times)"),
    open_flag: Optional[str] = typer.Option(None, "--open", help="Prompt to open a work item after query (true/false)"),
    top: Optional[int] = typer.Option(None, "--top", help="Default maximum work items to return"),
) -> None:
    """Configure WIQL query display settings."""
    updates = {}

    # Validate and collect updates
    if columns is not None:
        # Validate empty list
        if len(columns) == 0:
            typer.echo("Error: At least one column is required")
            raise typer.Exit(code=1)
        updates["wiql.columns"] = columns
    if column_names is not None:
        updates["wiql.column-names"] = column_names
    if open_flag is not None:
        if open_flag.lower() not in ("true", "false"):
            typer.echo("Error: --open must be 'true' or 'false'")
            raise typer.Exit(code=1)
        updates["wiql.open"] = open_flag.lower() == "true"
    if top is not None:
        if top < 1:
            typer.echo("Error: --top must be a positive integer")
            raise typer.Exit(code=1)
        updates["wiql.top"] = top

    # Validate column count match if both provided
    if columns is not None and column_names is not None:
        col_count = len(columns)
        name_count = len(column_names)
        if col_count != name_count:
            typer.echo(f"Error: Column count mismatch: {col_count} columns but {name_count} column names")
            raise typer.Exit(code=1)

    # Check that at least one option was provided
    if not updates:
        typer.echo("At least one configuration option must be provided")
        raise typer.Exit(code=1)

    # Update and save config
    updates_str = update_config_and_save(updates)
    typer.echo(f"Configuration saved: {updates_str}")


def validate_alias_name(alias: str) -> None:
    """Validate alias name format."""
    if not ALIAS_PATTERN.match(alias):
        typer.echo("Error: Alias must be 1-50 characters and contain only alphanumeric characters, hyphens, and underscores.")
        raise typer.Exit(code=1)


def validate_query_id(query_id: str) -> None:
    """Validate query ID is a valid UUID."""
    try:
        uuid.UUID(query_id)
    except ValueError:
        typer.echo("Error: Query ID must be a valid UUID (e.g., '12345678-1234-1234-1234-123456789abc').")
        raise typer.Exit(code=1)


@wiql_app.command("save")
def wiql_save(
    alias: str = typer.Option(..., "--alias", help="Alias name (alphanumeric, hyphens, underscores, max 50 chars)"),
    query_id: str = typer.Option(..., "--query-id", help="Azure DevOps query GUID"),
) -> None:
    """Save a query alias."""
    # Validate inputs
    validate_alias_name(alias)
    validate_query_id(query_id)

    # Check if alias already exists
    if ado_wiql_store.alias_exists(alias):
        typer.echo(f"Error: Alias '{alias}' already exists. Use 'ado wiql remove --alias {alias}' first or choose a different alias.")
        raise typer.Exit(code=1)

    # Save the alias
    try:
        ado_wiql_store.save_alias(alias, query_id)
        typer.echo(f"Saved alias '{alias}' -> {query_id}")
    except Exception as e:
        typer.echo(f"Error saving alias: {e}")
        raise typer.Exit(code=1)


@wiql_app.command("list")
def wiql_list() -> None:
    """List all saved query aliases."""
    try:
        aliases = ado_wiql_store.list_aliases()

        if not aliases:
            typer.echo("No saved query aliases. Use 'ado wiql save --alias <name> --query-id <guid>' to add one.")
            return

        # Create rich table
        console = Console(width=200)
        table = Table(show_header=True, header_style="bold cyan")

        table.add_column("Alias", no_wrap=True)
        table.add_column("Query ID", no_wrap=True)
        table.add_column("Created At", no_wrap=True)

        for record in aliases:
            table.add_row(
                record.alias,
                record.query_id,
                record.created_at.strftime("%Y-%m-%d %H:%M:%S")
            )

        console.print(table)

    except Exception as e:
        typer.echo(f"Error listing aliases: {e}")
        raise typer.Exit(code=1)


@wiql_app.command("remove")
def wiql_remove(
    alias: str = typer.Option(..., "--alias", help="Alias name to remove"),
) -> None:
    """Remove a saved query alias."""
    try:
        removed = ado_wiql_store.remove_alias(alias)
        if removed:
            typer.echo(f"Removed alias '{alias}'")
        else:
            typer.echo(f"Alias '{alias}' not found")
    except Exception as e:
        typer.echo(f"Error removing alias: {e}")
        raise typer.Exit(code=1)


def get_work_item_value(work_item, field: str) -> str:
    """Extract a value from a work item's fields."""
    field_mapping = {
        "id": lambda wi: str(wi.id),
        "title": lambda wi: wi.fields.get("System.Title", "N/A"),
        "type": lambda wi: wi.fields.get("System.WorkItemType", "N/A"),
        "state": lambda wi: wi.fields.get("System.State", "N/A"),
        "assigned_to": lambda wi: wi.fields.get("System.AssignedTo", {}).get("displayName", "Unassigned") if isinstance(wi.fields.get("System.AssignedTo"), dict) else str(wi.fields.get("System.AssignedTo", "Unassigned")),
    }

    getter = field_mapping.get(field)
    if getter:
        try:
            return getter(work_item)
        except (AttributeError, KeyError):
            return "N/A"
    return "N/A"


@wiql_app.callback(invoke_without_command=True)
def wiql_execute(
    ctx: typer.Context,
    alias: Optional[str] = typer.Option(None, "--alias", help="Alias of saved query"),
    query_id: Optional[str] = typer.Option(None, "--query-id", help="Query GUID (bypasses alias lookup)"),
    top: Optional[int] = typer.Option(None, "--top", help="Maximum number of work items to return"),
    open_item: Optional[bool] = typer.Option(None, "--open", help="Prompt to open a work item after listing"),
) -> None:
    """Execute a WIQL query and display results."""
    # If a subcommand was invoked, don't run this
    if ctx.invoked_subcommand is not None:
        return

    from src.common.ado_client import AdoClient
    from src.common.ado_exceptions import AdoClientError
    from src.common.ado_utils import build_ado_workitem_url

    # Validate that either alias or query_id is provided (but not both)
    if alias and query_id:
        typer.echo("Error: Cannot specify both --alias and --query-id. Use one or the other.")
        raise typer.Exit(code=1)

    if not alias and not query_id:
        typer.echo("Error: Must specify either --alias or --query-id.")
        typer.echo("Use 'ado wiql --alias <name>' to execute a saved query.")
        typer.echo("Use 'ado wiql --query-id <guid>' to execute a query directly.")
        raise typer.Exit(code=1)

    # Get config for defaults
    config = AdoConfig()

    # Determine effective query_id
    effective_query_id = query_id
    if alias:
        validate_alias_name(alias)
        effective_query_id = ado_wiql_store.get_query_id(alias)
        if not effective_query_id:
            # List available aliases
            aliases = ado_wiql_store.list_aliases()
            if aliases:
                alias_list = ", ".join([a.alias for a in aliases])
                typer.echo(f"Error: Alias '{alias}' not found.")
                typer.echo(f"Saved aliases: {alias_list}")
            else:
                typer.echo(f"Error: Alias '{alias}' not found. No aliases saved.")
            raise typer.Exit(code=1)
    else:
        validate_query_id(query_id)

    # Determine effective top
    effective_top = top if top is not None else config.wiql.top

    # Determine effective open setting
    effective_open = open_item if open_item is not None else config.wiql.open

    # Execute the query
    try:
        client = AdoClient(config)
        work_items = client.execute_query_by_id(effective_query_id, top=effective_top)
    except AdoClientError as e:
        typer.echo(f"Error: {e}")
        raise typer.Exit(code=1)

    if not work_items:
        typer.echo("No work items found matching this query.")
        return

    # Get columns and column names from config
    wiql_config = config.wiql
    columns = wiql_config.columns
    column_names = wiql_config.column_names

    # Create rich table
    console = Console(width=200)
    table = Table(show_header=True, header_style="bold cyan")

    # Add row ID column first
    table.add_column("#", style="dim", width=4)

    # Add data columns
    for column_name in column_names:
        table.add_column(column_name, no_wrap=True)

    # Add rows
    for idx, work_item in enumerate(work_items, start=1):
        row = [str(idx)]  # Start with row ID
        for col in columns:
            value = get_work_item_value(work_item, col)
            row.append(value)
        table.add_row(*row)

    console.print(table)

    # Handle --open flag
    if effective_open and work_items:
        selection = typer.prompt(
            "Enter # to open work item (or press Enter to skip)",
            default="",
            show_default=False,
        )
        if selection.strip():
            try:
                idx = int(selection.strip()) - 1
                if 0 <= idx < len(work_items):
                    url = build_ado_workitem_url(
                        config.server, config.org, config.project, work_items[idx].id
                    )
                    webbrowser.open(url)
                else:
                    typer.echo("Invalid selection.")
            except ValueError:
                typer.echo("Invalid input.")


# Project Commands

@project_app.callback(invoke_without_command=True)
def project_show(ctx: typer.Context) -> None:
    """Show current project when called without subcommand."""
    # If a subcommand was invoked, don't run this
    if ctx.invoked_subcommand is not None:
        return

    config_path = get_config_path()
    config = read_config(config_path)
    project = config.get("project")

    if project:
        typer.echo(f"Current project: {project}")
    else:
        typer.echo("No project configured. Use 'ado config set --project <name>' to set one.")


@project_app.command("list")
def project_list() -> None:
    """List all configured projects."""
    projects = ado_project_db.list_projects()

    if not projects:
        typer.echo("No projects configured. Use 'ado project add <name>' to add projects.")
        return

    # Get current active project
    config_path = get_config_path()
    config = read_config(config_path)
    active_project = config.get("project")

    typer.echo("Configured projects:")
    for idx, project in enumerate(projects, start=1):
        if project == active_project:
            typer.echo(f"  {idx}. {project} (active)")
        else:
            typer.echo(f"  {idx}. {project}")


@project_app.command("add")
def project_add(project_name: str) -> None:
    """Add a project to the list."""
    if ado_project_db.add_project(project_name):
        typer.echo(f"Added project '{project_name}' to the list.")
    else:
        typer.echo(f"Project '{project_name}' is already in the list.")


@project_app.command("remove")
def project_remove(project_name: str) -> None:
    """Remove a project from the list."""
    if ado_project_db.remove_project(project_name):
        typer.echo(f"Removed project '{project_name}' from the list.")
    else:
        typer.echo(f"Project '{project_name}' not found in the list.")
        raise typer.Exit(code=1)


@project_app.command("switch")
def project_switch() -> None:
    """Interactively switch the active project."""
    projects = ado_project_db.list_projects()

    if not projects:
        typer.echo("No projects configured. Use 'ado project add <name>' to add projects.")
        return

    # Get current active project
    config_path = get_config_path()
    config = read_config(config_path)
    active_project = config.get("project")

    # Display numbered list
    typer.echo("Select a project to switch to:")
    typer.echo("")
    for idx, project in enumerate(projects, start=1):
        if project == active_project:
            typer.echo(f"  {idx}. {project} (current)")
        else:
            typer.echo(f"  {idx}. {project}")
    typer.echo("")

    # Get user input
    selection = typer.prompt("Enter number (or press Enter to cancel)", default="", show_default=False)

    # Handle empty input (cancel)
    if not selection.strip():
        return

    # Validate input is a number
    try:
        selected_idx = int(selection.strip()) - 1
    except ValueError:
        typer.echo("Error: Please enter a valid number.")
        raise typer.Exit(code=1)

    # Validate selection is in range
    if selected_idx < 0 or selected_idx >= len(projects):
        typer.echo("Error: Invalid selection. Active project unchanged.")
        raise typer.Exit(code=1)

    # Switch to selected project
    selected_project = projects[selected_idx]
    config["project"] = selected_project
    write_config(config_path, config)
    typer.echo(f"Switched to project: {selected_project}")


if __name__ == "__main__":
    app()
