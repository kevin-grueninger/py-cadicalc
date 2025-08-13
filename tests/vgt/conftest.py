"""VGT test configuration and fixtures.

This module exposes VGT fixtures to pytest for the VGT test suite.
"""

# Import all VGT fixtures so they're available to pytest
import pytest

# Import fixtures - they are imported here to make them available to pytest
from .fixtures.shared_fixtures import (  # noqa: F401
    load_patient,
    loaded_table_model,
    vgt_app,
    vgt_capture_logs,
    vgt_config,
)

# Mark all VGT tests with the 'gui' marker to prevent resource manager resets


def pytest_configure(config):  # type: ignore[misc]
    """Configure VGT test environment."""
    config.addinivalue_line(
        "markers", "gui: mark test as GUI-related to preserve ResourceManager state"
    )


def pytest_collection_modifyitems(config, items):  # type: ignore[misc]
    """Mark all VGT tests with 'gui' marker."""
    for item in items:
        if "vgt" in str(item.fspath):
            item.add_marker(pytest.mark.gui)
