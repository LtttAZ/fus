"""ADO CLI build commands."""

import typer
import webbrowser
from typing import Optional
from rich.console import Console
from rich.table import Table
from src.common.ado_config import AdoConfig
from src.common.ado_repo_db import get_id_by_name
from src.common.ado_client import AdoClient
from src.common.ado_exceptions import AdoClientError
from src.common.ado_utils import build_ado_build_url, get_nested_value

build_app = typer.Typer(help="Build commands")


@build_app.command("list")
def build_list(
    repo_name: str = typer.Option(..., "--repo-name", help="Repository name"),
    top: Optional[int] = typer.Option(None, "--top", help="Max builds to return (overrides build.top config)"),
) -> None:
    """List recent builds for a repository."""
    # Look up repo ID from cache
    repo_id = get_id_by_name(repo_name)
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
def build_config_cmd(
    columns: Optional[list[str]] = typer.Option(None, "--columns", help="Build columns to display (can be specified multiple times)"),
    column_names: Optional[list[str]] = typer.Option(None, "--column-names", help="Column display names (can be specified multiple times)"),
    open_flag: Optional[str] = typer.Option(None, "--open", help="Prompt to open a build after listing (true/false)"),
    top: Optional[int] = typer.Option(None, "--top", help="Default maximum builds to return"),
) -> None:
    """Configure build display settings."""
    from src.cli.ado_config import update_config_and_save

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