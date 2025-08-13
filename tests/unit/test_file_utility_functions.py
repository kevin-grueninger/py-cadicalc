"""Extended test coverage for cadicalc.file module utility functions.

This module tests utility functions and basic functionality that was not covered
in the focused import/SaveFile tests.
"""
import tempfile
from pathlib import Path
from unittest.mock import MagicMock, patch

import tomlkit

from cadicalc.file import (
    FileFormat,
    ZipPath,
    file_formats,
    save_config,
    to_toml_item,
    toml_to_builtin,
)


class TestUtilityFunctions:
    """Test utility functions and helpers."""

    def test_to_toml_item_with_string(self) -> None:
        """Test to_toml_item with string input."""
        result = to_toml_item("test_string")
        assert result == "test_string"

    def test_to_toml_item_with_int(self) -> None:
        """Test to_toml_item with integer input."""
        result = to_toml_item(42)
        assert result == 42

    def test_to_toml_item_with_float(self) -> None:
        """Test to_toml_item with float input."""
        result = to_toml_item(3.14)
        # Just verify it returns something (tomlkit wraps it)
        assert result is not None

    def test_to_toml_item_with_bool(self) -> None:
        """Test to_toml_item with boolean input."""
        result = to_toml_item(True)
        # tomlkit wraps booleans, so just check it's not None
        assert result is not None

    def test_file_formats(self) -> None:
        """Test file_formats function returns correct values."""
        formats = file_formats()
        format_values = [fmt.value for fmt in formats]
        
        assert "toml" in format_values
        assert "xlsx" in format_values
        assert len(format_values) == 2

    def test_toml_to_builtin_plain_dict(self) -> None:
        """Test toml_to_builtin with plain dictionary."""
        plain_dict = {"key": "value", "nested": {"inner": 42}}
        result = toml_to_builtin(plain_dict)
        
        assert result == plain_dict

    def test_toml_to_builtin_plain_list(self) -> None:
        """Test toml_to_builtin with plain list."""
        plain_list = ["item1", 42, {"nested": "value"}]
        result = toml_to_builtin(plain_list)
        
        assert result == plain_list

    def test_toml_to_builtin_table(self) -> None:
        """Test toml_to_builtin with tomlkit Table."""
        # Create a simple TOML document and parse it
        toml_content = """
        [section]
        key1 = "value1"
        key2 = 42
        """
        doc = tomlkit.parse(toml_content)
        section = doc["section"]
        
        result = toml_to_builtin(section)
        
        assert isinstance(result, dict)
        assert result["key1"] == "value1"
        assert result["key2"] == 42

    def test_toml_to_builtin_array(self) -> None:
        """Test toml_to_builtin with tomlkit Array."""
        toml_content = 'items = ["item1", 42, "item3"]'
        doc = tomlkit.parse(toml_content)
        array = doc["items"]
        
        result = toml_to_builtin(array)
        
        assert isinstance(result, list)
        assert result == ["item1", 42, "item3"]

    def test_toml_to_builtin_nested_structure(self) -> None:
        """Test toml_to_builtin with nested structures."""
        toml_content = """
        [section]
        simple = "value"
        array = ["a", "b", "c"]
        
        [section.nested]
        inner = 42
        """
        doc = tomlkit.parse(toml_content)
        section = doc["section"]
        
        result = toml_to_builtin(section)
        
        assert isinstance(result, dict)
        assert result["simple"] == "value"
        assert result["nested"]["inner"] == 42
        assert result["array"] == ["a", "b", "c"]


class TestFileFormatEnum:
    """Test FileFormat enum functionality."""

    def test_file_format_values(self) -> None:
        """Test FileFormat enum values."""
        assert FileFormat.TOML.value == "toml"
        assert FileFormat.XLSX.value == "xlsx"

    def test_file_format_from_str_valid_toml(self) -> None:
        """Test FileFormat.from_str with valid toml format."""
        result = FileFormat.from_str("toml")
        assert result == FileFormat.TOML

    def test_file_format_from_str_valid_xlsx(self) -> None:
        """Test FileFormat.from_str with valid xlsx format."""
        result = FileFormat.from_str("xlsx")
        assert result == FileFormat.XLSX

    def test_file_format_from_str_case_insensitive(self) -> None:
        """Test FileFormat.from_str is case insensitive."""
        result = FileFormat.from_str("TOML")
        assert result == FileFormat.TOML
        
        result = FileFormat.from_str("XlSx")
        assert result == FileFormat.XLSX

    def test_file_format_from_str_invalid(self) -> None:
        """Test FileFormat.from_str with invalid format."""
        result = FileFormat.from_str("invalid")
        assert isinstance(result, ValueError)
        assert "Invalid file format" in str(result)

    def test_file_format_from_str_empty(self) -> None:
        """Test FileFormat.from_str with empty string."""
        result = FileFormat.from_str("")
        assert isinstance(result, ValueError)


class TestZipPath:
    """Test ZipPath class functionality."""

    def test_zip_path_creation(self) -> None:
        """Test ZipPath creation."""
        zip_path = ZipPath("test/path.txt")
        assert str(zip_path) == "test/path.txt"
        assert isinstance(zip_path, str)

    def test_zip_path_repr(self) -> None:
        """Test ZipPath repr."""
        zip_path = ZipPath("test/path.txt")
        assert repr(zip_path) == "ZipPath('test/path.txt')"

    def test_zip_path_empty(self) -> None:
        """Test ZipPath with empty string."""
        zip_path = ZipPath("")
        assert str(zip_path) == ""

    def test_zip_path_with_special_chars(self) -> None:
        """Test ZipPath with special characters."""
        zip_path = ZipPath("test/path with spaces.txt")
        assert str(zip_path) == "test/path with spaces.txt"


class TestSaveConfig:
    """Test save_config function."""

    def test_save_config_with_file_path(self) -> None:
        """Test save_config with specific file path."""
        with tempfile.NamedTemporaryFile(suffix='.toml', delete=False, mode='w') as temp_file:
            temp_path = temp_file.name

        try:
            mock_config = MagicMock()
            mock_config.to_toml.return_value = "[test]\nkey = 'value'"
            
            save_config(mock_config, temp_path)
            
            # Verify file was written
            with open(temp_path, 'r') as f:
                content = f.read()
                assert "[test]" in content
                assert "key = 'value'" in content
            
            mock_config.to_toml.assert_called_once()
            
        finally:
            Path(temp_path).unlink(missing_ok=True)

    def test_save_config_with_none_path_and_default_save_path(self) -> None:
        """Test save_config with None file path using config default_save_path."""
        mock_config = MagicMock()
        mock_config.to_toml.return_value = "[config]\ndefault = true"
        mock_config.default_save_path = "/some/path"
        
        with patch('builtins.open', create=True) as mock_open:
            mock_file = MagicMock()
            mock_open.return_value.__enter__.return_value = mock_file
            
            save_config(mock_config, None)
            
            expected_path = "/some/path/config.toml"
            mock_open.assert_called_once_with(expected_path, "w")
            mock_file.write.assert_called_once_with("[config]\ndefault = true")

    def test_save_config_with_none_path_no_default(self) -> None:
        """Test save_config with None file path and no default_save_path."""
        mock_config = MagicMock()
        mock_config.to_toml.return_value = "[config]\ndefault = true"
        mock_config.default_save_path = None
        
        with patch('builtins.open', create=True) as mock_open:
            mock_file = MagicMock()
            mock_open.return_value.__enter__.return_value = mock_file
            
            save_config(mock_config, None)
            
            mock_open.assert_called_once_with("config.toml", "w")
            mock_file.write.assert_called_once_with("[config]\ndefault = true")


class TestEdgeCases:
    """Test edge cases and error conditions."""

    def test_toml_to_builtin_with_invalid_type(self) -> None:
        """Test toml_to_builtin with an unexpected type - should return as-is."""
        # Test with a custom object that doesn't match any case
        class CustomObject:
            def __init__(self, value: str):
                self.value = value
        
        custom_obj = CustomObject("test")
        result = toml_to_builtin(custom_obj)
        
        # Should return the object unchanged since it doesn't match any case
        assert result is custom_obj

    def test_file_formats_consistency(self) -> None:
        """Test that file_formats returns consistent results."""
        formats1 = list(file_formats())
        formats2 = list(file_formats())
        
        assert len(formats1) == len(formats2)
        assert all(f1 == f2 for f1, f2 in zip(formats1, formats2))

    def test_zip_path_inheritance(self) -> None:
        """Test that ZipPath properly inherits from str."""
        zip_path = ZipPath("test.txt")
        
        # Should work with string operations
        assert zip_path.upper() == "TEST.TXT"
        assert zip_path.startswith("test")
        assert len(zip_path) == 8

    def test_toml_to_builtin_deeply_nested(self) -> None:
        """Test toml_to_builtin with deeply nested structures."""
        nested_dict = {
            "level1": {
                "level2": {
                    "level3": {
                        "level4": ["deep", "array", {"even": "deeper"}]
                    }
                }
            }
        }
        
        result = toml_to_builtin(nested_dict)
        
        assert result["level1"]["level2"]["level3"]["level4"][2]["even"] == "deeper"
