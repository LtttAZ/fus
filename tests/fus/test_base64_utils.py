"""Unit tests for fus base64 utilities."""

import base64
import tempfile
from pathlib import Path

import pytest
import typer
from typer.testing import CliRunner

from src.common.fus_base64_utils import (
    encode_file_to_base64,
    split_base64_file,
    validate_input_file,
    validate_split_size,
    check_output_file_exists,
)

runner = CliRunner()


class TestValidateInputFile:
    """Test input file validation."""

    def test_valid_file(self, tmp_path):
        """Test validation passes for existing file."""
        test_file = tmp_path / "test.txt"
        test_file.write_text("Hello, World!")

        # Should not raise
        validate_input_file(test_file)

    def test_file_not_found(self, tmp_path):
        """Test validation fails for non-existent file."""
        test_file = tmp_path / "nonexistent.txt"

        with pytest.raises(typer.Exit) as exc_info:
            validate_input_file(test_file)

        assert exc_info.value.exit_code == 1

    def test_directory_path(self, tmp_path):
        """Test validation fails for directory path."""
        with pytest.raises(typer.Exit) as exc_info:
            validate_input_file(tmp_path)

        assert exc_info.value.exit_code == 1


class TestValidateSplitSize:
    """Test split size validation."""

    def test_valid_positive_size(self):
        """Test validation passes for positive size."""
        # Should not raise
        validate_split_size(100)
        validate_split_size(1)
        validate_split_size(4096)

    def test_zero_size(self):
        """Test validation fails for zero."""
        with pytest.raises(typer.Exit) as exc_info:
            validate_split_size(0)

        assert exc_info.value.exit_code == 1

    def test_negative_size(self):
        """Test validation fails for negative."""
        with pytest.raises(typer.Exit) as exc_info:
            validate_split_size(-100)

        assert exc_info.value.exit_code == 1


class TestEncodeFileToBase64:
    """Test base64 encoding functionality."""

    def test_encode_text_file(self, tmp_path):
        """Test encoding a simple text file."""
        input_file = tmp_path / "input.txt"
        output_file = tmp_path / "output.txt"
        input_file.write_text("Hello, World!")

        size = encode_file_to_base64(input_file, output_file)

        assert output_file.exists()
        assert size > 0
        encoded_content = output_file.read_text()
        expected = base64.b64encode(b"Hello, World!").decode()
        assert encoded_content == expected

    def test_encode_binary_file(self, tmp_path):
        """Test encoding a binary file."""
        input_file = tmp_path / "input.bin"
        output_file = tmp_path / "output.txt"
        binary_data = bytes(range(256))
        input_file.write_bytes(binary_data)

        size = encode_file_to_base64(input_file, output_file)

        assert output_file.exists()
        assert size > 0
        encoded_content = output_file.read_bytes()
        expected = base64.b64encode(binary_data)
        assert encoded_content == expected

    def test_encode_empty_file(self, tmp_path):
        """Test encoding an empty file."""
        input_file = tmp_path / "empty.txt"
        output_file = tmp_path / "output.txt"
        input_file.write_text("")

        size = encode_file_to_base64(input_file, output_file)

        assert output_file.exists()
        assert size == 0
        assert output_file.read_text() == ""

    def test_encode_large_file(self, tmp_path):
        """Test encoding a large file (streaming test)."""
        input_file = tmp_path / "large.bin"
        output_file = tmp_path / "output.txt"
        # Create 1MB file - large enough to test streaming but not too slow
        large_data = b"x" * (1 * 1024 * 1024)
        input_file.write_bytes(large_data)

        size = encode_file_to_base64(input_file, output_file)

        assert output_file.exists()
        assert size > 0
        # Verify content is correct
        expected = base64.b64encode(large_data)
        assert output_file.read_bytes() == expected


class TestSplitBase64File:
    """Test base64 file splitting functionality."""

    def test_split_into_multiple_files(self, tmp_path):
        """Test splitting creates multiple files."""
        base64_file = tmp_path / "base64.txt"
        # Create 100 bytes of base64 content
        content = b"A" * 100
        base64_file.write_bytes(content)

        output_prefix = str(tmp_path / "split")
        created_files = split_base64_file(base64_file, 30, output_prefix)

        assert len(created_files) == 4  # 30, 30, 30, 10
        assert all(f.exists() for f in created_files)

        # Verify sizes
        assert created_files[0].stat().st_size == 30
        assert created_files[1].stat().st_size == 30
        assert created_files[2].stat().st_size == 30
        assert created_files[3].stat().st_size == 10

    def test_split_exact_size(self, tmp_path):
        """Test splitting when content exactly matches split size."""
        base64_file = tmp_path / "base64.txt"
        content = b"A" * 100
        base64_file.write_bytes(content)

        output_prefix = str(tmp_path / "split")
        created_files = split_base64_file(base64_file, 100, output_prefix)

        assert len(created_files) == 1
        assert created_files[0].stat().st_size == 100

    def test_split_no_split_needed(self, tmp_path):
        """Test splitting when content smaller than split size."""
        base64_file = tmp_path / "base64.txt"
        content = b"A" * 50
        base64_file.write_bytes(content)

        output_prefix = str(tmp_path / "split")
        created_files = split_base64_file(base64_file, 100, output_prefix)

        assert len(created_files) == 1
        assert created_files[0].stat().st_size == 50

    def test_split_empty_file(self, tmp_path):
        """Test splitting an empty file."""
        base64_file = tmp_path / "base64.txt"
        base64_file.write_bytes(b"")

        output_prefix = str(tmp_path / "split")
        created_files = split_base64_file(base64_file, 100, output_prefix)

        assert len(created_files) == 0

    def test_split_content_integrity(self, tmp_path):
        """Test that split content can be reassembled."""
        base64_file = tmp_path / "base64.txt"
        original_content = b"ABCDEFGHIJ" * 10  # 100 bytes
        base64_file.write_bytes(original_content)

        output_prefix = str(tmp_path / "split")
        created_files = split_base64_file(base64_file, 25, output_prefix)

        # Reassemble and verify
        reassembled = b""
        for f in created_files:
            reassembled += f.read_bytes()

        assert reassembled == original_content


class TestCheckOutputFileExists:
    """Test output file existence check."""

    def test_file_does_not_exist(self, tmp_path):
        """Test returns False when file doesn't exist."""
        output_file = tmp_path / "new_file.txt"

        result = check_output_file_exists(output_file)

        assert result is False

    def test_file_exists(self, tmp_path):
        """Test returns True and warns when file exists."""
        output_file = tmp_path / "existing.txt"
        output_file.write_text("content")

        result = check_output_file_exists(output_file)

        assert result is True
