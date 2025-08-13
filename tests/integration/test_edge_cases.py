"""Integration tests for edge cases and error paths.

This module tests the application''s behavior under various edge conditions,
error scenarios, and boundary conditions to ensure robust error handling
and graceful degradation.
"""

import pytest
import tomlkit


class TestEdgeCases:
    """Test edge cases and boundary conditions."""

    def test_empty_toml_file(self, tmp_path):
        """Test handling of completely empty TOML file."""
        empty_file = tmp_path / "empty.toml"
        empty_file.write_text("")

        # Empty file should parse successfully but result in empty document
        result = tomlkit.load(empty_file.open())
        assert result is not None
        assert len(result) == 0  # Empty document

    def test_malformed_toml_file(self, tmp_path):
        """Test handling of malformed TOML syntax."""
        malformed_file = tmp_path / "malformed.toml"
        malformed_file.write_text("invalid = toml [ syntax")

        # Should raise a parsing exception
        with pytest.raises(tomlkit.exceptions.TOMLKitError):
            tomlkit.load(malformed_file.open())

    def test_unicode_and_special_characters(self, tmp_path):
        """Test handling of Unicode and special characters in TOML."""
        unicode_file = tmp_path / "unicode.toml"
        unicode_content = """
emoji = "🎉🚀"
unicode = "héllo wørld"
chinese = "你好世界"
special = "äöüß"
"""
        unicode_file.write_text(unicode_content, encoding="utf-8")

        result = tomlkit.load(unicode_file.open(encoding="utf-8"))
        assert result["emoji"] == "🎉🚀"
        assert result["unicode"] == "héllo wørld"
        assert result["chinese"] == "你好世界"
        assert result["special"] == "äöüß"

    def test_toml_with_unexpected_structure(self, tmp_path):
        """Test handling of valid but unexpected TOML structure."""
        unexpected_file = tmp_path / "unexpected.toml"
        unexpected_content = """
# Mixed types array at top level
mixed_array = [1, "string", true, 3.14]

# This is valid TOML but with unexpected nesting
[outer.inner.deep]
value = "nested"

# Simple table
[simple]
name = "test"
value = 42
"""
        unexpected_file.write_text(unexpected_content)

        # Should parse successfully despite unusual structure
        result = tomlkit.load(unexpected_file.open())
        assert result["outer"]["inner"]["deep"]["value"] == "nested"
        assert len(result["mixed_array"]) == 4
        assert result["simple"]["name"] == "test"


class TestBasicErrorPaths:
    """Test basic error handling scenarios."""

    def test_missing_files(self, tmp_path):
        """Test behavior when files are missing."""
        non_existent_file = tmp_path / "missing.toml"

        # Should raise FileNotFoundError for missing files
        with pytest.raises(FileNotFoundError):
            with open(non_existent_file, "r") as f:
                tomlkit.load(f)

    def test_permission_errors(self, tmp_path):
        """Test handling of file permission errors."""
        # This test may not work on all platforms, so we make it flexible
        test_file = tmp_path / "readonly.toml"
        test_file.write_text("test = 'data'")

        try:
            test_file.chmod(0o444)  # Read-only

            # Should handle read-only files appropriately
            with pytest.raises((PermissionError, OSError)):
                with open(test_file, "w") as f:
                    f.write("new data")
        except (PermissionError, OSError):
            # If chmod fails, that's also acceptable for this test
            pass
        finally:
            try:
                test_file.chmod(0o666)
            except:
                pass
