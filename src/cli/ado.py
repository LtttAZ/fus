"""ADO (Azure DevOps) CLI tool."""

import typer

# Import subcommand modules
from src.cli.ado_config import config_app
from src.cli.ado_repo import repo_app
from src.cli.ado_workitem import workitem_app
from src.cli.ado_build import build_app
from src.cli.ado_wiql import wiql_app
from src.cli.ado_project import project_app

app = typer.Typer(help="Azure DevOps CLI tool")

# Register subcommand groups
app.add_typer(config_app, name="config")
app.add_typer(repo_app, name="repo")
app.add_typer(workitem_app, name="workitem")
app.add_typer(workitem_app, name="wi")
app.add_typer(build_app, name="build")
app.add_typer(wiql_app, name="wiql")
app.add_typer(project_app, name="project")


if __name__ == "__main__":
    app()
