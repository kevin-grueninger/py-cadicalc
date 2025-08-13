"""Unit tests for file utility functions in cadicalc.file module.

This module tests individual utility functions that don't require complex setup
or file system operations.
"""

import pytest
import tomlkit
from pathlib import Path
from typing import ValuesView, Any

from cadicalc.file import (
    FileFormat, 
    file_formats, 
    to_toml_item, 
    toml_to_builtin,
    detect_file_format
)
from cadicalc import util


class TestFileFormat:
    """Test the FileFormat enum and related functions."""

    def test_file_format_enum_values(self) -> None:
        """Test that FileFormat enum has expected values."""
        assert FileFormat.TOML.value == "toml"
        assert FileFormat.XLSX.value == "xlsx"  # Fixed typo

    def test_from_str_valid_formats(self) -> None:
        """Test FileFormat.from_str with valid format strings."""
        # The function expects uppercase in __members__, but takes any case
        assert FileFormat.from_str("TOML") == FileFormat.TOML
        assert FileFormat.from_str("XLSX") == FileFormat.XLSX

    def test_from_str_invalid_format(self) -> None:
        """Test FileFormat.from_str with invalid format string."""
        result = FileFormat.from_str("invalid")
        assert isinstance(result, ValueError)
        assert "Invalid file format" in str(result)

    def test_from_str_lowercase_formats(self) -> None:
        """Test FileFormat.from_str with lowercase format strings."""
        # Lowercase strings should work due to fmt.lower() in implementation
        result = FileFormat.from_str("toml")
        assert result == FileFormat.TOML
        
        result = FileFormat.from_str("xlsx")
        assert result == FileFormat.XLSX

    def test_from_str_empty_string(self) -> None:
        """Test FileFormat.from_str with empty string."""
        result = FileFormat.from_str("")
        assert isinstance(result, ValueError)

    def test_file_formats_function(self) -> None:
        """Test file_formats() returns all available formats."""
        formats = file_formats()
        assert isinstance(formats, ValuesView)
        
        format_list = list(formats)
        assert FileFormat.TOML in format_list
        assert FileFormat.XLSX in format_list
        assert len(format_list) == 2


class TestTomlConversion:
    """Test TOML conversion utility functions."""

    def test_to_toml_item_string(self) -> None:
        """Test converting string to TOML item."""
        result = to_toml_item("test_string")
        # Should convert to tomlkit String item
        assert str(result) == "test_string"
        assert hasattr(result, 'value')  # tomlkit items have a value attribute

    def test_to_toml_item_integer(self) -> None:
        """Test converting integer to TOML item."""
        result = to_toml_item(42)
        assert str(result) == "42"
        assert hasattr(result, 'value')

    def test_to_toml_item_float(self) -> None:
        """Test converting float to TOML item."""
        result = to_toml_item(3.14)
        assert str(result) == "3.14"
        assert hasattr(result, 'value')

    def test_to_toml_item_boolean(self) -> None:
        """Test converting boolean to TOML item."""
        result = to_toml_item(True)
        assert str(result) == "True"
        assert hasattr(result, 'value')
        
        result = to_toml_item(False)
        assert str(result) == "False"
        assert hasattr(result, 'value')

    def test_to_toml_item_list(self) -> None:
        """Test converting list to TOML item."""
        test_list = [1, "two", 3.0]
        result = to_toml_item(test_list)
        assert isinstance(result, list)  # Lists remain as lists through tomlkit.item()
        assert result == test_list

    def test_to_toml_item_dict(self) -> None:
        """Test converting dict to TOML item."""
        test_dict = {"key1": "value1", "key2": 42}
        result = to_toml_item(test_dict)
        assert isinstance(result, dict)  # Dicts remain as dicts through tomlkit.item()
        assert result == test_dict


class TestTomlToBuiltin:
    """Test toml_to_builtin conversion function."""

    def test_toml_table_conversion(self) -> None:
        """Test converting TOML Table to dict."""
        # Create a TOML table
        doc = tomlkit.document()
        doc["key1"] = "value1"
        doc["key2"] = 42
        
        result = toml_to_builtin(doc)
        assert isinstance(result, dict)
        assert result["key1"] == "value1"
        assert result["key2"] == 42

    def test_toml_array_conversion(self) -> None:
        """Test converting TOML Array to list."""
        # Create a TOML array correctly
        array = tomlkit.array()
        array.append(1)
        array.append(2)
        array.append("three")
        
        result = toml_to_builtin(array)
        assert isinstance(result, list)
        assert result == [1, 2, "three"]

    def test_toml_inline_table_conversion(self) -> None:
        """Test converting TOML InlineTable to dict."""
        # Create an inline table
        inline_table = tomlkit.inline_table()
        inline_table["x"] = 1
        inline_table["y"] = 2
        
        result = toml_to_builtin(inline_table)
        assert isinstance(result, dict)
        assert result == {"x": 1, "y": 2}

    def test_toml_string_conversion(self) -> None:
        """Test converting TOML String to str."""
        toml_string = tomlkit.string("test string")
        result = toml_to_builtin(toml_string)
        assert isinstance(result, str)
        assert result == "test string"

    def test_toml_integer_conversion(self) -> None:
        """Test converting TOML Integer to int."""
        toml_int = tomlkit.integer(42)
        result = toml_to_builtin(toml_int)
        assert isinstance(result, int)
        assert result == 42

    def test_toml_float_conversion(self) -> None:
        """Test converting TOML Float to float."""
        toml_float = tomlkit.float_(3.14)
        result = toml_to_builtin(toml_float)
        assert isinstance(result, float)
        assert result == pytest.approx(3.14)

    def test_nested_toml_structure_conversion(self) -> None:
        """Test converting nested TOML structures."""
        # Create complex nested structure
        doc = tomlkit.document()
        section = tomlkit.table()
        
        # Add array properly
        array = tomlkit.array()
        array.extend([1, 2, 3])
        section["array"] = array
        
        # Add nested table
        nested = tomlkit.inline_table()
        nested["key"] = "value"
        section["nested"] = nested
        
        doc["section"] = section
        
        result = toml_to_builtin(doc)
        assert isinstance(result, dict)
        assert result["section"]["array"] == [1, 2, 3]
        assert result["section"]["nested"]["key"] == "value"

    def test_builtin_dict_passthrough(self) -> None:
        """Test that regular dicts are processed recursively."""
        test_dict = {"key": {"nested": "value"}}
        result = toml_to_builtin(test_dict)
        assert result == test_dict

    def test_builtin_list_passthrough(self) -> None:
        """Test that regular lists are processed recursively."""
        test_list = [1, {"nested": "value"}, [2, 3]]
        result = toml_to_builtin(test_list)
        assert result == test_list

    def test_other_types_passthrough(self) -> None:
        """Test that other types are returned as-is."""
        assert toml_to_builtin(True) is True
        assert toml_to_builtin(42) == 42
        assert toml_to_builtin("string") == "string"


class TestDetectFileFormat:
    """Test file format detection function."""

    def test_detect_toml_format(self, tmp_path: Path) -> None:
        """Test detecting TOML format."""
        toml_file = tmp_path / "test.toml"
        toml_file.write_text("key = 'value'")
        
        result = detect_file_format(toml_file)
        assert result == "toml"

    def test_detect_xlsx_format(self, tmp_path: Path) -> None:
        """Test detecting XLSX format."""
        xlsx_file = tmp_path / "test.xlsx"
        xlsx_file.write_bytes(b"dummy xlsx content")  # Just a placeholder
        
        result = detect_file_format(xlsx_file)
        assert result == "xlsx"

    def test_detect_xls_format(self, tmp_path: Path) -> None:
        """Test detecting XLS format."""
        xls_file = tmp_path / "test.xls"
        xls_file.write_bytes(b"dummy xls content")
        
        result = detect_file_format(xls_file)
        assert result == "xlsx"  # Both .xls and .xlsx return "xlsx"

    def test_detect_zip_format_with_meta(self, tmp_path: Path) -> None:
        """Test detecting ZIP format with meta.json (SaveFile format)."""
        import zipfile
        
        zip_file = tmp_path / "test.zip"
        with zipfile.ZipFile(zip_file, "w") as zf:
            zf.writestr("meta.json", '{"version": "1.0"}')
            zf.writestr("patient.toml", "name = 'Test'")
        
        result = detect_file_format(zip_file)
        assert result == "zip"

    def test_detect_zip_format_without_meta(self, tmp_path: Path) -> None:
        """Test detecting ZIP format without meta.json."""
        import zipfile
        
        zip_file = tmp_path / "test.zip"
        with zipfile.ZipFile(zip_file, "w") as zf:
            zf.writestr("random.txt", "content")
        
        result = detect_file_format(zip_file)
        assert result == "unknown"

    def test_detect_invalid_zip(self, tmp_path: Path) -> None:
        """Test detecting invalid ZIP file."""
        zip_file = tmp_path / "invalid.zip"
        zip_file.write_text("This is not a ZIP file")
        
        result = detect_file_format(zip_file)
        assert result == "unknown"

    def test_detect_unknown_extension(self, tmp_path: Path) -> None:
        """Test detecting file with unknown extension."""
        unknown_file = tmp_path / "test.unknown"
        unknown_file.write_text("some content")
        
        result = detect_file_format(unknown_file)
        assert result == "unknown"

    def test_detect_nonexistent_file(self, tmp_path: Path) -> None:
        """Test detecting non-existent file."""
        nonexistent = tmp_path / "does_not_exist.toml"
        
        result = detect_file_format(nonexistent)
        assert result == "unknown"

    def test_detect_case_insensitive_extensions(self, tmp_path: Path) -> None:
        """Test that extension detection is case-insensitive."""
        toml_file = tmp_path / "test.TOML"
        toml_file.write_text("key = 'value'")
        
        result = detect_file_format(toml_file)
        assert result == "toml"
        
        xlsx_file = tmp_path / "test.XLSX"
        xlsx_file.write_bytes(b"dummy content")
        
        result = detect_file_format(xlsx_file)
        assert result == "xlsx"


class TestEdgeCases:
    """Test edge cases and error conditions."""

    def test_empty_toml_structures(self) -> None:
        """Test conversion of empty TOML structures."""
        # Empty table
        empty_table = tomlkit.table()
        result = toml_to_builtin(empty_table)
        assert result == {}
        
        # Empty array
        empty_array = tomlkit.array()
        result = toml_to_builtin(empty_array)
        assert result == []
        
        # Empty inline table
        empty_inline = tomlkit.inline_table()
        result = toml_to_builtin(empty_inline)
        assert result == {}

    def test_file_format_from_str_with_whitespace(self) -> None:
        """Test FileFormat.from_str with whitespace."""
        # The current implementation doesn't handle whitespace, so it should fail
        result = FileFormat.from_str(" toml ")
        assert isinstance(result, ValueError)

    def test_detect_file_format_with_pathlib_path(self, tmp_path: Path) -> None:
        """Test detect_file_format works with pathlib.Path objects."""
        toml_file = tmp_path / "test.toml"
        toml_file.write_text("key = 'value'")
        
        # Pass Path object directly
        result = detect_file_format(toml_file)
        assert result == "toml"
