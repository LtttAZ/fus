"""ADO CLI WIQL query commands."""

import re
import uuid
import typer
import webbrowser
from typing import Optional
from rich.console import Console
from rich.table import Table
from src.common import ado_wiql_store
from src.common.ado_config import AdoConfig
from src.common.ado_client import AdoClient
from src.common.ado_exceptions import AdoClientError
from src.common.ado_utils import build_ado_workitem_url

wiql_app = typer.Typer(help="WIQL query commands")

ALIAS_PATTERN = re.compile(r'^[a-zA-Z0-9_-]{1,50}$')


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


@wiql_app.command("config")
def wiql_config_cmd(
    columns: Optional[list[str]] = typer.Option(None, "--columns", help="WIQL columns to display (can be specified multiple times)"),
    column_names: Optional[list[str]] = typer.Option(None, "--column-names", help="Column display names (can be specified multiple times)"),
    open_flag: Optional[str] = typer.Option(None, "--open", help="Prompt to open a work item after query (true/false)"),
    top: Optional[int] = typer.Option(None, "--top", help="Default maximum work items to return"),
) -> None:
    """Configure WIQL query display settings."""
    from src.cli.ado_config import update_config_and_save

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