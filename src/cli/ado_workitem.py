"""ADO CLI work item commands."""

import typer
import webbrowser
from src.common.ado_config import AdoConfig
from src.common.ado_utils import build_ado_workitem_url

workitem_app = typer.Typer(help="Work item commands")


@workitem_app.command("browse")
def workitem_browse(
    id: int = typer.Option(..., "--id", help="Work item ID"),
) -> None:
    """Open a work item in the default web browser."""
    config = AdoConfig()
    url = build_ado_workitem_url(config.server, config.org, config.project, id)
    typer.echo(f"Opening: {url}")
    webbrowser.open(url)
