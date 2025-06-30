"""Autouse fixture to reset the ResourceManager singleton for test isolation."""

from collections.abc import Generator

import pytest

from cadicalc.resource import ResourceManager


@pytest.fixture(autouse=True)
def reset_resource_manager() -> Generator[None, None, None]:
    """Reset the global ResourceManager singleton before and after each test."""
    ResourceManager._instance = None
    yield
    ResourceManager._instance = None
