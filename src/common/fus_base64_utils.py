"""Base64 encoding utilities for FUS CLI.

This module provides file-based base64 encoding and splitting functionality
with memory-efficient streaming for large files.
"""

import base64
import os
from pathlib import Path
from typing import Optional

import typer


def validate_input_file(path: Path) -> None:
    """Validate that input file exists and is readable.

    Args:
        path: Path to input file to validate

    Raises:
        typer.Exit: With code 1 if validation fails
    """
    if not path.exists():
        typer.echo(f"Error: File not found: {path}")
        raise typer.Exit(code=1)

    if not path.is_file():
        typer.echo(f"Error: Path is a directory: {path}")
        raise typer.Exit(code=1)

    if not os.access(path, os.R_OK):
        typer.echo(f"Error: Permission denied: {path}")
        raise typer.Exit(code=1)


def validate_split_size(size: int) -> None:
    """Validate that split size is a positive integer.

    Args:
        size: Split size in bytes to validate

    Raises:
        typer.Exit: With code 1 if validation fails
    """
    if size <= 0:
        typer.echo("Error: Split size must be a positive integer")
        raise typer.Exit(code=1)


def encode_file_to_base64(input_path: Path, output_path: Path) -> int:
    """Encode a file to base64 format.

    Reads the input file in chunks, encodes to base64, and writes to output file.
    This implementation streams the file to handle large files efficiently.

    Args:
        input_path: Path to input file to encode
        output_path: Path to output file for base64 content

    Returns:
        Size of the output file in bytes

    Raises:
        typer.Exit: With code 1 if encoding fails
    """
    chunk_size = 1024 * 1024  # 1MB chunks for memory efficiency

    try:
        with open(input_path, "rb") as input_file, open(output_path, "wb") as output_file:
            while True:
                chunk = input_file.read(chunk_size)
                if not chunk:
                    break
                encoded_chunk = base64.b64encode(chunk)
                output_file.write(encoded_chunk)
    except OSError as e:
        typer.echo(f"Error: Failed to encode file: {e}")
        raise typer.Exit(code=1)

    return output_path.stat().st_size


def split_base64_file(
    base64_path: Path,
    split_size: int,
    output_prefix: str
) -> list[Path]:
    """Split a base64 file into chunks of specified size.

    Args:
        base64_path: Path to base64-encoded file to split
        split_size: Maximum size in bytes for each split file
        output_prefix: Prefix for output files (e.g., "test_base64_split")

    Returns:
        List of paths to created split files

    Raises:
        typer.Exit: With code 1 if splitting fails
    """
    created_files: list[Path] = []
    chunk_size = 1024 * 1024  # 1MB buffer for reading

    try:
        with open(base64_path, "rb") as f:
            file_number = 1
            current_size = 0
            current_file: Optional[Path] = None
            current_handle = None

            while True:
                chunk = f.read(chunk_size)
                if not chunk:
                    break

                # Process chunk byte by byte for splitting
                for byte in chunk:
                    # Start new file if needed
                    if current_file is None or current_handle is None:
                        current_file = Path(f"{output_prefix}_{file_number}.txt")
                        current_handle = open(current_file, "wb")
                        created_files.append(current_file)
                        current_size = 0

                    # Write byte
                    current_handle.write(bytes([byte]))
                    current_size += 1

                    # Check if we need to rotate to next file
                    if current_size >= split_size:
                        current_handle.close()
                        current_handle = None
                        current_file = None
                        file_number += 1

            # Close final file if open
            if current_handle is not None:
                current_handle.close()

    except OSError as e:
        typer.echo(f"Error: Failed to split file: {e}")
        raise typer.Exit(code=1)

    return created_files


def check_output_file_exists(path: Path) -> bool:
    """Check if output file exists and warn user.

    Args:
        path: Path to output file to check

    Returns:
        True if file exists (and warning was shown), False otherwise
    """
    if path.exists():
        typer.echo(f"Warning: Overwriting existing file: {path}")
        return True
    return False
