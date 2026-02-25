"""ADO CLI repository commands."""

import fnmatch
import typer
import webbrowser
from pathlib import Path
from typing import Optional
from rich.console import Console
from rich.table import Table
from src.common.ado_config import AdoConfig
from src.common.git_utils import is_git_repository, get_remote_url, get_current_branch
from src.common.ado_utils import parse_ado_remote_url, build_ado_repo_url, get_nested_value
from src.common.ado_repo_db import upsert_all
from src.common.ado_client import AdoClient
from src.common.ado_exceptions import AdoClientError

repo_app = typer.Typer(help="Repository commands")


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


@repo_app.command("list")
def repo_list(
    pattern: Optional[str] = typer.Option(None, "--pattern", "--patt", help="Filter repositories by name using glob pattern"),
    open_repo: Optional[bool] = typer.Option(None, "--open", help="Prompt to open a repository in browser after listing (defaults to repo.open config)"),
) -> None:
    """List all repositories in the project."""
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
def repo_config_cmd(
    columns: Optional[list[str]] = typer.Option(None, "--columns", help="Repo columns to display (can be specified multiple times)"),
    column_names: Optional[list[str]] = typer.Option(None, "--column-names", help="Column display names (can be specified multiple times)"),
    open_flag: Optional[str] = typer.Option(None, "--open", help="Prompt to open a repo after listing (true/false)"),
) -> None:
    """Configure repository display settings."""
    from src.cli.ado_config import update_config_and_save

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