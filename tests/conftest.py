"""Autouse fixture to reset the ResourceManager singleton for test isolation."""

from collections.abc import Generator

import pytest

from cadicalc.resource import ResourceManager


@pytest.fixture(autouse=True)
def reset_resource_manager(request) -> Generator[None, None, None]:
    """Reset the global ResourceManager singleton before and after each test."""
    # Do not reset for GUI/VGT tests that rely on shared ResourceManager
    if hasattr(request, "node") and request.node.get_closest_marker("gui"):
        yield
        return
    ResourceManager._instance = None
    yield
    ResourceManager._instance = None
