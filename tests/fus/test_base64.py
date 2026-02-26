"""Integration tests for fus base64 command."""

import base64
from pathlib import Path

import pytest
from typer.testing import CliRunner

from src.cli.fus import app

runner = CliRunner()


class TestEncodeTextFile:
    """Test encoding text files."""

    def test_simple_text_file(self, tmp_path):
        """Test encoding a simple text file."""
        input_file = tmp_path / "test.txt"
        input_file.write_text("Hello, World!")
        expected_output = tmp_path / "test_base64.txt"

        result = runner.invoke(app, ["base64", "-f", str(input_file)])

        assert result.exit_code == 0
        assert expected_output.exists()
        encoded_content = expected_output.read_text()
        expected = base64.b64encode(b"Hello, World!").decode()
        assert encoded_content == expected
        assert "Created" in result.stdout or "test_base64.txt" in result.stdout

    def test_multiline_text_file(self, tmp_path):
        """Test encoding a multiline text file."""
        input_file = tmp_path / "test.txt"
        # Use binary write to avoid platform-specific line endings
        content = "Line 1\nLine 2\nLine 3"
        input_file.write_bytes(content.encode())
        expected_output = tmp_path / "test_base64.txt"

        result = runner.invoke(app, ["base64", "-f", str(input_file)])

        assert result.exit_code == 0
        assert expected_output.exists()
        encoded_content = expected_output.read_text()
        expected = base64.b64encode(content.encode()).decode()
        assert encoded_content == expected


class TestEncodeBinaryFile:
    """Test encoding binary files."""

    def test_binary_file(self, tmp_path):
        """Test encoding a binary file."""
        input_file = tmp_path / "test.bin"
        binary_data = bytes(range(256))
        input_file.write_bytes(binary_data)
        expected_output = tmp_path / "test_base64.txt"

        result = runner.invoke(app, ["base64", "-f", str(input_file)])

        assert result.exit_code == 0
        assert expected_output.exists()
        encoded_content = expected_output.read_bytes()
        expected = base64.b64encode(binary_data)
        assert encoded_content == expected

    def test_png_like_binary(self, tmp_path):
        """Test encoding PNG-like binary data."""
        input_file = tmp_path / "image.png"
        # PNG header magic bytes + some data
        png_data = b"\x89PNG\r\n\x1a\n" + b"x" * 100
        input_file.write_bytes(png_data)
        expected_output = tmp_path / "image_base64.txt"

        result = runner.invoke(app, ["base64", "-f", str(input_file)])

        assert result.exit_code == 0
        assert expected_output.exists()
        encoded_content = expected_output.read_bytes()
        expected = base64.b64encode(png_data)
        assert encoded_content == expected


class TestMissingFileOption:
    """Test error when file option is missing."""

    def test_no_file_option(self):
        """Test error when -f option is not provided."""
        result = runner.invoke(app, ["base64"])

        assert result.exit_code == 2
        # Error message can be in stdout or stderr
        output = result.stdout + result.stderr
        assert "Missing option" in output or "-f" in output or "required" in output.lower()


class TestFileNotFound:
    """Test error handling for non-existent files."""

    def test_nonexistent_file(self, tmp_path):
        """Test error when file doesn't exist."""
        input_file = tmp_path / "nonexistent.txt"

        result = runner.invoke(app, ["base64", "-f", str(input_file)])

        assert result.exit_code == 1
        assert "not found" in result.stdout.lower()


class TestDirectoryInput:
    """Test error handling for directory input."""

    def test_directory_path(self, tmp_path):
        """Test error when path is a directory."""
        result = runner.invoke(app, ["base64", "-f", str(tmp_path)])

        assert result.exit_code == 1
        assert "directory" in result.stdout.lower()


class TestEmptyFile:
    """Test encoding empty files."""

    def test_empty_file(self, tmp_path):
        """Test encoding an empty file creates empty output."""
        input_file = tmp_path / "empty.txt"
        input_file.write_text("")
        expected_output = tmp_path / "empty_base64.txt"

        result = runner.invoke(app, ["base64", "-f", str(input_file)])

        assert result.exit_code == 0
        assert expected_output.exists()
        assert expected_output.stat().st_size == 0


class TestOverwriteWarning:
    """Test warning when output file exists."""

    def test_overwrite_existing(self, tmp_path):
        """Test warning when output file already exists."""
        input_file = tmp_path / "test.txt"
        input_file.write_text("Hello")
        existing_output = tmp_path / "test_base64.txt"
        existing_output.write_text("old content")

        result = runner.invoke(app, ["base64", "-f", str(input_file)])

        assert result.exit_code == 0
        assert "Warning" in result.stdout or "overwriting" in result.stdout.lower()
        # Verify file was overwritten
        new_content = existing_output.read_text()
        expected = base64.b64encode(b"Hello").decode()
        assert new_content == expected


class TestSplitOutput:
    """Test split functionality."""

    def test_split_output(self, tmp_path):
        """Test splitting creates multiple files."""
        # Create file that will produce ~60 bytes of base64 output
        input_file = tmp_path / "test.txt"
        input_file.write_bytes(b"A" * 45)  # 45 bytes -> 60 bytes base64
        expected_output = tmp_path / "test_base64.txt"
        expected_split_1 = tmp_path / "test_base64_split_1.txt"
        expected_split_2 = tmp_path / "test_base64_split_2.txt"

        result = runner.invoke(app, ["base64", "-f", str(input_file), "--split", "40"])

        assert result.exit_code == 0
        assert expected_output.exists()
        assert expected_split_1.exists()
        assert expected_split_2.exists()
        # First split should be 40 bytes, second should be remainder (~20)
        assert expected_split_1.stat().st_size == 40
        assert expected_split_2.stat().st_size > 0

    def test_split_no_split_needed(self, tmp_path):
        """Test no split files created when under size."""
        input_file = tmp_path / "test.txt"
        input_file.write_text("Hello")  # Small file
        expected_output = tmp_path / "test_base64.txt"
        expected_split = tmp_path / "test_base64_split_1.txt"

        result = runner.invoke(app, ["base64", "-f", str(input_file), "--split", "10000"])

        assert result.exit_code == 0
        assert expected_output.exists()
        assert not expected_split.exists()

    def test_split_exact_size(self, tmp_path):
        """Test one split file when content exactly matches size."""
        input_file = tmp_path / "test.txt"
        # Create content that produces exactly 40 bytes of base64
        # 30 bytes -> 40 bytes base64
        input_file.write_bytes(b"B" * 30)
        expected_output = tmp_path / "test_base64.txt"
        expected_split_1 = tmp_path / "test_base64_split_1.txt"
        expected_split_2 = tmp_path / "test_base64_split_2.txt"

        result = runner.invoke(app, ["base64", "-f", str(input_file), "--split", "40"])

        assert result.exit_code == 0
        assert expected_output.exists()
        assert expected_split_1.exists()
        # Should only have 1 split file
        assert not expected_split_2.exists()
        assert expected_split_1.stat().st_size == 40

    def test_split_content_integrity(self, tmp_path):
        """Test that split content can be reassembled."""
        input_file = tmp_path / "test.txt"
        content = b"Test content for splitting integrity check"
        input_file.write_bytes(content)

        result = runner.invoke(app, ["base64", "-f", str(input_file), "--split", "20"])

        assert result.exit_code == 0

        # Read base64 output
        base64_output = tmp_path / "test_base64.txt"
        full_content = base64_output.read_bytes()

        # Reassemble split files
        reassembled = b""
        for i in range(1, 10):  # Check up to 9 split files
            split_file = tmp_path / f"test_base64_split_{i}.txt"
            if split_file.exists():
                reassembled += split_file.read_bytes()
            else:
                break

        assert reassembled == full_content
