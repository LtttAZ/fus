"""Pytest configuration for ADO CLI tests."""

import pytest
import tempfile
import shutil
from pathlib import Path
from unittest.mock import patch
from typer.testing import CliRunner

# Pre-import ado module so its 'read_config' reference binds to the real function
# BEFORE any tests run their patches. Without this, if ado.py is first imported
# during a test_build_list test (which patches ado_config.read_config), ado.py
# captures the Mock instead of the real function. The Mock persists in ado.py's
# namespace after the patch is restored, causing subsequent tests to receive
# stale Mock return values (TestOrg/TestProject) instead of reading the real file.
import src.cli.ado  # noqa: F401


@pytest.fixture
def temp_config_dir():
    """Create a temporary config directory for testing."""
    temp_dir = tempfile.mkdtemp()
    try:
        yield temp_dir
    finally:
        shutil.rmtree(temp_dir, ignore_errors=True)


@pytest.fixture
def runner():
    """Create a CliRunner for testing."""
    return CliRunner()


@pytest.fixture
def mock_config_dir(temp_config_dir):
    """Mock the config directory for test isolation.

    Patches Path.home() to return the temp directory, which affects get_config_path()
    that now uses Path.home() / '.fus' / 'ado.yaml'.
    """
    config_path = Path(temp_config_dir) / ".fus" / "ado.yaml"

    def mock_get_config_path():
        return config_path

    with patch('pathlib.Path.home', return_value=Path(temp_config_dir)), \
         patch('src.common.ado_config.get_config_path', side_effect=mock_get_config_path), \
         patch('src.cli.ado_config.get_config_path', side_effect=mock_get_config_path), \
         patch('src.cli.ado_project.get_config_path', side_effect=mock_get_config_path):
        yield temp_config_dir
