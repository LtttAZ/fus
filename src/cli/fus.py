"""FUS - File Utility Suite CLI.

Main entry point for the fus command-line tool.
"""

import sys
from pathlib import Path

# Add project root to path for imports
project_root = Path(__file__).parent.parent.parent
sys.path.insert(0, str(project_root))

import typer
from src.cli.fus_base64 import base64_app

app = typer.Typer(help="FUS - File Utility Suite")

# Register subcommands
app.add_typer(base64_app, name="base64")

if __name__ == "__main__":
    app()
