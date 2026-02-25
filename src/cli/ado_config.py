"""ADO CLI config commands."""

import typer
from typing import Optional
from src.common.ado_config import get_config_path, read_config, write_config, get_default_config

config_app = typer.Typer(help="Manage configuration")


def set_nested_value(config: dict, key: str, value) -> None:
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
