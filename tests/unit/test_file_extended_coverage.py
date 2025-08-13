"""Comprehensive test suite for cadicalc.file module - Extended Coverage.

This module provides extensive testing for utility functions, helper classes,
and edge cases not covered in the focused tests.
"""
import json
import tempfile
import zipfile
from datetime import datetime
from pathlib import Path
from unittest.mock import MagicMock, patch

import tomlkit

from cadicalc.file import (
    Change,
    ChangePath,
    ChangeType,
    ChangeUri,
    Diff,
    FileFormat,
    MetaData,
    SaveFile,
    ZipPath,
    file_formats,
    save_config,
    save_patient_data,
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
        assert result == 3.14

    def test_to_toml_item_with_bool(self) -> None:
        """Test to_toml_item with boolean input."""
        result = to_toml_item(True)
        # tomlkit.item(True) returns a Bool item with Python-style capitalization
        assert str(result) == "True"

    def test_to_toml_item_with_none(self) -> None:
        """Test to_toml_item with None input raises ConvertError."""
        import pytest
        with pytest.raises(tomlkit.exceptions.ConvertError):
            to_toml_item(None)

    def test_file_formats(self) -> None:
        """Test file_formats function returns correct values."""
        formats = file_formats()
        format_values = [fmt.value for fmt in formats]
        
        assert "toml" in format_values
        assert "xlsx" in format_values
        assert len(format_values) == 2

    def test_toml_to_builtin_string(self) -> None:
        """Test toml_to_builtin with tomlkit String."""
        # Create a proper tomlkit string using tomlkit.item()
        toml_string = tomlkit.item("test")
        result = toml_to_builtin(toml_string)
        assert result == "test"

    def test_toml_to_builtin_integer(self) -> None:
        """Test toml_to_builtin with tomlkit Integer."""
        # Create a proper tomlkit integer using tomlkit.item()
        toml_int = tomlkit.item(42)
        result = toml_to_builtin(toml_int)
        assert result == 42

    def test_toml_to_builtin_float(self) -> None:
        """Test toml_to_builtin with tomlkit Float."""
        # Create a proper tomlkit float using tomlkit.item()
        toml_float = tomlkit.item(3.14)
        result = toml_to_builtin(toml_float)
        assert result == 3.14

    def test_toml_to_builtin_table(self) -> None:
        """Test toml_to_builtin with tomlkit Table."""
        table = tomlkit.table()
        table["key1"] = "value1"
        table["key2"] = 42
        
        result = toml_to_builtin(table)
        
        assert isinstance(result, dict)
        assert result["key1"] == "value1"
        assert result["key2"] == 42

    def test_toml_to_builtin_array(self) -> None:
        """Test toml_to_builtin with tomlkit Array."""
        array = tomlkit.array()
        array.append("item1")
        array.append(42)
        
        result = toml_to_builtin(array)
        
        assert isinstance(result, list)
        assert result == ["item1", 42]

    def test_toml_to_builtin_nested_structure(self) -> None:
        """Test toml_to_builtin with nested structures."""
        table = tomlkit.table()
        nested_table = tomlkit.table()
        nested_table["nested_key"] = "nested_value"
        table["nested"] = nested_table
        
        array = tomlkit.array()
        array.append("array_item")
        table["array"] = array
        
        result = toml_to_builtin(table)
        
        assert isinstance(result, dict)
        assert result["nested"]["nested_key"] == "nested_value"
        assert result["array"] == ["array_item"]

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


class TestChangePath:
    """Test ChangePath class functionality."""

    def test_change_path_with_path(self) -> None:
        """Test ChangePath with Path object."""
        test_path = Path("test/file.txt")
        change_path = ChangePath(test_path)
        
        assert change_path.file() == test_path
        assert str(change_path) == test_path.as_posix()
        assert repr(change_path) == f"ChangePath({test_path.as_posix()})"

    def test_change_path_with_string(self) -> None:
        """Test ChangePath with string path."""
        from typing import cast
        test_path_str = cast(ChangeUri, "test/file.txt")
        change_path = ChangePath(test_path_str)
        
        assert change_path.file() == Path("test/file.txt")
        assert str(change_path) == test_path_str

    def test_change_path_range_none(self) -> None:
        """Test ChangePath range method returns None for entire file changes."""
        # Use Path object to create entire_file=True
        test_path = Path("test.txt")
        change_path = ChangePath(test_path)
        assert change_path.range() is None


class TestChangeAndDiff:
    """Test Change and Diff classes."""

    def test_change_type_enum(self) -> None:
        """Test ChangeType enum values."""
        assert ChangeType.ADD.value == "add"
        assert ChangeType.REMOVE.value == "remove"
        assert ChangeType.UPDATE.value == "update"

    def test_change_to_dict(self) -> None:
        """Test Change.to_dict method."""
        from datetime import datetime
        from typing import cast
        change_path = ChangePath(cast(ChangeUri, "test.txt"))
        test_date = datetime(2025, 8, 1, 12, 0, 0)
        change = Change(
            date=test_date,
            path=change_path,
            type=ChangeType.UPDATE
        )
        
        result = change.to_dict()
        
        assert result["path"] == str(change_path)
        assert result["type"] == "update"
        assert result["date"] == test_date.isoformat()

    def test_diff_to_dict(self) -> None:
        """Test Diff.to_dict method."""
        from datetime import datetime
        from typing import cast
        
        test_date = datetime(2025, 8, 1, 12, 0, 0)
        change1 = Change(
            date=test_date,
            path=ChangePath(cast(ChangeUri, "file1.txt")),
            type=ChangeType.ADD
        )
        change2 = Change(
            date=test_date,
            path=ChangePath(cast(ChangeUri, "file2.txt")),
            type=ChangeType.REMOVE
        )
        
        diff = Diff(
            date=test_date,
            changes=[change1, change2],
            data={}  # Use empty dict to avoid TomlType issues
        )
        
        result = diff.to_dict()
        
        assert result["date"] == test_date.isoformat()
        assert len(result["changes"]) == 2
        assert isinstance(result["data"], dict)
        assert result["changes"][0]["type"] == "add"
        assert result["changes"][1]["type"] == "remove"


class TestMetaData:
    """Test MetaData dataclass."""

    def test_metadata_creation(self) -> None:
        """Test MetaData creation."""
        creation_date = datetime(2025, 1, 1)
        last_updated = datetime(2025, 8, 1)
        
        metadata = MetaData(
            version="1.0.0",
            last_updated=last_updated,
            creation_date=creation_date,
            change_history=None
        )
        
        assert metadata.version == "1.0.0"
        assert metadata.last_updated == last_updated
        assert metadata.creation_date == creation_date
        assert metadata.change_history is None

    def test_metadata_with_history(self) -> None:
        """Test MetaData with change history."""
        creation_date = datetime(2025, 1, 1)
        last_updated = datetime(2025, 8, 1)
        
        # Create a proper Diff with the correct constructor parameters
        diff = Diff(
            date=datetime(2025, 7, 1),
            changes=[],
            data={}
        )
        
        metadata = MetaData(
            version="1.1.0",
            last_updated=last_updated,
            creation_date=creation_date,
            change_history=[diff]
        )
        
        assert len(metadata.change_history) == 1
        assert metadata.change_history[0].date == datetime(2025, 7, 1)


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

    def test_save_config_with_none_path(self) -> None:
        """Test save_config with None file path (uses default)."""
        mock_config = MagicMock()
        mock_config.to_toml.return_value = "[config]\ndefault = true"
        mock_config.default_save_path = "/tmp/test"
        
        with patch('builtins.open', create=True) as mock_open:
            with patch('cadicalc.file.os.makedirs') as mock_makedirs:
                with patch('cadicalc.file.Path') as mock_path_class:
                    # Mock Path behavior
                    mock_path = MagicMock()
                    mock_path.parent.exists.return_value = True
                    mock_path_class.return_value = mock_path
                    
                    mock_file = MagicMock()
                    mock_open.return_value.__enter__.return_value = mock_file
                    
                    save_config(mock_config, None)
                    
                    # Verify it tried to open the expected path
                    mock_open.assert_called_once_with("/tmp/test/config.toml", "w")
                    mock_file.write.assert_called_once_with("[config]\ndefault = true")


class TestSavePatientDataFunction:
    """Test save_patient_data function."""

    def test_save_patient_data_new_format_zip(self) -> None:
        """Test save_patient_data with new ZIP format."""
        with tempfile.NamedTemporaryFile(suffix='.zip', delete=False) as temp_file:
            temp_path = Path(temp_file.name)

        temp_path.unlink()  # Remove so SaveFile can create it

        try:
            mock_patient = MagicMock()
            mock_patient.as_toml.return_value.as_string.return_value = "test toml content"
            
            with patch('cadicalc.__version__', '1.0.0'):
                result = save_patient_data(
                    patient=mock_patient,
                    save_path=temp_path,
                    file_format="zip",
                    use_new_format=True
                )
            
            assert result is None  # Success
            assert temp_path.exists()
            
        finally:
            temp_path.unlink(missing_ok=True)

    def test_save_patient_data_legacy_toml(self) -> None:
        """Test save_patient_data with legacy TOML format."""
        with tempfile.NamedTemporaryFile(suffix='.toml', delete=False) as temp_file:
            temp_path = Path(temp_file.name)

        temp_path.unlink()

        try:
            mock_patient = MagicMock()
            mock_patient.as_toml.return_value.as_string.return_value = "[patient]\nname = 'Test'"
            
            result = save_patient_data(
                patient=mock_patient,
                save_path=temp_path,
                file_format="toml",
                use_new_format=False
            )
            
            assert result is None  # Success
            assert temp_path.exists()
            
            # Verify content
            with open(temp_path, 'r') as f:
                content = f.read()
                assert "[patient]" in content
                assert "name = 'Test'" in content
            
        finally:
            temp_path.unlink(missing_ok=True)

    def test_save_patient_data_unsupported_format(self) -> None:
        """Test save_patient_data with unsupported format."""
        mock_patient = MagicMock()
        
        result = save_patient_data(
            patient=mock_patient,
            save_path="test.txt",
            file_format="txt",
            use_new_format=False
        )
        
        assert isinstance(result, OSError)
        assert "Unsupported file format" in str(result)

    def test_save_patient_data_xlsx_not_implemented(self) -> None:
        """Test save_patient_data with XLSX format (conversion error with mock)."""
        mock_patient = MagicMock()
        
        result = save_patient_data(
            patient=mock_patient,
            save_path="test.xlsx",
            file_format="xlsx",
            use_new_format=False
        )
        
        assert isinstance(result, OSError)
        assert "Failed to save XLSX file" in str(result)


class TestSaveFileAdvanced:
    """Test SaveFile advanced functionality."""

    def test_save_file_list_files_with_archive(self) -> None:
        """Test SaveFile._list_files with provided archive."""
        with tempfile.NamedTemporaryFile(suffix='.zip', delete=False) as temp_file:
            temp_path = Path(temp_file.name)

        temp_path.unlink()

        try:
            # Create a ZIP file with some content
            with zipfile.ZipFile(temp_path, 'w') as zf:
                zf.writestr("file1.txt", "content1")
                zf.writestr("file2.txt", "content2")
                zf.writestr("meta.json", '{"version": "1.0.0"}')

            save_file = SaveFile(temp_path)
            
            with zipfile.ZipFile(temp_path, 'r') as zf:
                files = save_file._list_files(zf)
            
            file_names = [str(f) for f in files]
            assert "file1.txt" in file_names
            assert "file2.txt" in file_names
            assert "meta.json" in file_names
            
        finally:
            temp_path.unlink(missing_ok=True)

    def test_save_file_load_meta_data_with_archive(self) -> None:
        """Test SaveFile._load_meta_data with provided archive."""
        with tempfile.NamedTemporaryFile(suffix='.zip', delete=False) as temp_file:
            temp_path = Path(temp_file.name)

        temp_path.unlink()

        try:
            # Create metadata
            meta_data = {
                "version": "1.2.3",
                "last_updated": "2025-08-01T12:00:00",
                "creation_date": "2025-01-01T00:00:00",
                "change_history": []
            }
            
            # Create ZIP with metadata
            with zipfile.ZipFile(temp_path, 'w') as zf:
                zf.writestr("meta.json", json.dumps(meta_data))

            save_file = SaveFile(temp_path)
            
            with zipfile.ZipFile(temp_path, 'r') as zf:
                save_file._load_meta_data(zf)
            
            assert save_file.meta_data is not None
            assert save_file.meta_data.version == "1.2.3"
            assert save_file.meta_data.last_updated.isoformat() == "2025-08-01T12:00:00"
            assert save_file.meta_data.creation_date.isoformat() == "2025-01-01T00:00:00"
            
        finally:
            temp_path.unlink(missing_ok=True)

    def test_save_file_get_diff_found(self) -> None:
        """Test SaveFile.get_diff when diff is found."""
        save_file = SaveFile("test.zip")
        
        target_date = datetime(2025, 8, 1, 12, 0, 0)
        target_diff = Diff(
            date=target_date,
            changes=[],
            data={}
        )
        other_diff = Diff(
            date=datetime(2025, 7, 1),
            changes=[],
            data={}
        )
        
        save_file.data_diff = [other_diff, target_diff]
        
        result = save_file.get_diff(date=target_date, name=None, change=None)
        
        assert result == target_diff

    def test_save_file_get_diff_partial_match(self) -> None:
        """Test SaveFile.get_diff with partial matching."""
        save_file = SaveFile(Path("test.zip"))
        
        target_date = datetime(2025, 8, 1, 12, 0, 0)
        target_diff = Diff(
            date=target_date,
            changes=[],
            data={}
        )
        
        save_file.data_diff = [target_diff]
        
        # Match by date only
        result = save_file.get_diff(date=target_date, name=None, change=None)
        assert result == target_diff
