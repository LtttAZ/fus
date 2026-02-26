"""FUS Base64 encoding subcommand."""

import typer
from pathlib import Path
from src.common.fus_base64_utils import (
    encode_file_to_base64,
    split_base64_file,
    validate_input_file,
    validate_split_size,
    check_output_file_exists,
)

base64_app = typer.Typer(help="Encode files to base64 format")


@base64_app.callback(invoke_without_command=True)
def base64_main(
    ctx: typer.Context,
    file: Path = typer.Option(..., "-f", "--file", help="Input file to encode"),
    split: int = typer.Option(None, "--split", help="Split output into chunks of specified byte size")
) -> None:
    """Encode a file to base64 format."""
    # If a subcommand was invoked, don't run this
    if ctx.invoked_subcommand is not None:
        return

    # Validate input file
    validate_input_file(file)

    # Determine output path
    output_path = file.parent / f"{file.stem}_base64.txt"

    # Check if output exists (warn)
    check_output_file_exists(output_path)

    # Encode file
    output_size = encode_file_to_base64(file, output_path)
    typer.echo(f"Created: {output_path} ({output_size} bytes)")

    # Handle split if requested
    if split is not None:
        validate_split_size(split)
        # Only split if output is >= split size (creates at least one split file)
        if output_size >= split:
            split_prefix = file.parent / f"{file.stem}_base64_split"
            split_files = split_base64_file(output_path, split, str(split_prefix))
            for split_file in split_files:
                size = split_file.stat().st_size
                typer.echo(f"Created: {split_file} ({size} bytes)")
