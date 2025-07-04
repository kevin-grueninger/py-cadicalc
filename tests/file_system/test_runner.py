"""Test runner for file system tests.

This file demonstrates how to run the organized file system tests.

Usage:
    python -m pytest tests/file_system/ -v
    python -m pytest tests/file_system/test_new_save_system.py -v
    python -m pytest tests/file_system/test_conversion_regression.py -v
"""

from pathlib import Path


def test_module_organization():
    """Test that the file system test modules are properly organized."""
    file_system_dir = Path(__file__).parent

    # Check that core files exist
    assert (file_system_dir / "__init__.py").exists()
    assert (file_system_dir / "test_new_save_system.py").exists()
    assert (file_system_dir / "test_conversion_regression.py").exists()

    print("✅ File system test modules are properly organized")


if __name__ == "__main__":
    test_module_organization()
    print("\nTo run the file system tests:")
    print("  python -m pytest tests/file_system/ -v")
    print("  python -m pytest tests/file_system/test_new_save_system.py -v")
    print("  python -m pytest tests/file_system/test_conversion_regression.py -v")
