"""ADO CLI project commands."""

import typer
from src.common import ado_project_db
from src.common.ado_config import get_config_path, read_config, write_config

project_app = typer.Typer(help="Project management commands")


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
