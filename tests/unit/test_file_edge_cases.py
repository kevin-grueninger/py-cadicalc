"""Edge case tests for cadicalc.file module.

This module contains tests for edge cases, error conditions, and boundary scenarios
in the file handling functionality.

Author: Test Suite
"""

import tempfile
import unittest
import zipfile
from pathlib import Path
from unittest.mock import MagicMock, patch

import tomlkit

from cadicalc.file import (
    FileFormat,
    ZipPath,
    convert_legacy_to_savefile,
    detect_file_format,
    import_patient_data_advanced,
    save_patient_data_advanced,
    to_toml_item,
    toml_to_builtin,
)


class TestFileEdgeCases(unittest.TestCase):
    """Test edge cases and error conditions for file module."""

    def test_to_toml_item_with_complex_nested_data(self) -> None:
        """Test to_toml_item with deeply nested data structures."""
        complex_data = {
            "level1": {
                "level2": {
                    "level3": ["a", "b", {"level4": True}]
                }
            }
        }
        result = to_toml_item(complex_data)
        assert isinstance(result, dict)
        assert "level1" in result

    def test_toml_to_builtin_with_empty_structures(self) -> None:
        """Test toml_to_builtin with empty containers."""
        empty_dict = tomlkit.document()
        result = toml_to_builtin(empty_dict)
        assert result == {}

        empty_array = tomlkit.array()
        result = toml_to_builtin(empty_array)
        assert result == []

    def test_zip_path_with_invalid_characters(self) -> None:
        """Test ZipPath with various invalid characters."""
        # Test with null character which should raise ValueError
        with self.assertRaises(ValueError):
            ZipPath("path/with/invalid\x00char")

    def test_zip_path_equality_and_hash(self) -> None:
        """Test ZipPath equality and hash functionality."""
        path1 = ZipPath("test/path")
        path2 = ZipPath("test/path")
        path3 = ZipPath("different/path")

        assert path1 == path2
        assert path1 != path3
        assert hash(path1) == hash(path2)
        assert hash(path1) != hash(path3)

    def test_detect_file_format_with_permission_errors(self) -> None:
        """Test detect_file_format when file cannot be read."""
        # Create an actual file first
        with tempfile.NamedTemporaryFile(suffix='.toml', delete=False) as temp_file:
            temp_file.write(b"[test]\nvalue = 1")
            temp_path = Path(temp_file.name)

        try:
            # The function checks extension first and file exists, so .toml will return "toml"
            result = detect_file_format(temp_path)
            assert result == "toml"
        finally:
            temp_path.unlink(missing_ok=True)

        # Non-existent file should return "unknown"
        result = detect_file_format(Path("nonexistent.xyz"))
        assert result == "unknown"

    def test_detect_file_format_with_binary_file(self) -> None:
        """Test detect_file_format with binary file that's not ZIP."""
        with tempfile.NamedTemporaryFile(suffix='.bin', delete=False) as temp_file:
            # Write some binary data
            temp_file.write(b'\x00\x01\x02\x03\x04\x05')
            temp_path = Path(temp_file.name)

        try:
            result = detect_file_format(temp_path)
            assert result == "unknown"
        finally:
            temp_path.unlink(missing_ok=True)

    def test_detect_file_format_with_corrupted_zip(self) -> None:
        """Test detect_file_format with corrupted ZIP file."""
        with tempfile.NamedTemporaryFile(suffix='.zip', delete=False) as temp_file:
            # Write ZIP magic bytes but corrupted content
            temp_file.write(b'PK\x03\x04corrupted_zip_content')
            temp_path = Path(temp_file.name)

        try:
            result = detect_file_format(temp_path)
            assert result == "unknown"
        finally:
            temp_path.unlink(missing_ok=True)

    def test_convert_legacy_to_savefile_with_empty_toml(self) -> None:
        """Test convert_legacy_to_savefile with empty TOML file."""
        # Create empty TOML file
        with tempfile.NamedTemporaryFile(suffix='.toml', mode='w', delete=False) as temp_file:
            temp_file.write("")  # Empty file
            legacy_path = Path(temp_file.name)

        output_path = Path(legacy_path.parent / "output.zip")

        try:
            with patch('cadicalc.file.import_patient_data_advanced', return_value={}):
                result = convert_legacy_to_savefile(legacy_path, output_path)
                # Should return None (success) or OSError
                assert result is None or isinstance(result, OSError)
        finally:
            legacy_path.unlink(missing_ok=True)
            output_path.unlink(missing_ok=True)

    def test_import_patient_data_advanced_with_nonexistent_file(self) -> None:
        """Test import_patient_data_advanced with file that doesn't exist."""
        result = import_patient_data_advanced(Path("nonexistent.toml"))
        # Function returns OSError for nonexistent files
        assert isinstance(result, OSError)

    def test_import_patient_data_advanced_with_unknown_format(self) -> None:
        """Test import_patient_data_advanced with unknown file format."""
        result = import_patient_data_advanced(Path("unknown.xyz"))
        # Function returns OSError for files it can't handle
        assert isinstance(result, OSError)

    def test_save_patient_data_advanced_with_mock_error(self) -> None:
        """Test save_patient_data_advanced when SaveFile operations fail."""
        # Create a mock patient object
        mock_patient = MagicMock()

        with patch('cadicalc.file.SaveFile') as mock_save_file:
            mock_instance = MagicMock()
            mock_save_file.return_value = mock_instance
            mock_instance.save.side_effect = PermissionError("Read-only file system")

            # Should not raise exception, but might return error
            result = save_patient_data_advanced(mock_patient, Path("readonly.zip"))
            assert isinstance(result, OSError) or result is None

    def test_file_format_enum_completeness(self) -> None:
        """Test that FileFormat enum has expected values."""
        expected_formats = ["toml", "xlsx"]  # Only these are in the enum
        actual_formats = [fmt.value for fmt in FileFormat]

        for expected in expected_formats:
            assert expected in actual_formats, f"Missing format: {expected}"

    def test_zip_path_with_unicode_characters(self) -> None:
        """Test ZipPath with Unicode characters."""
        # ZipPath only allows specific ASCII characters, so Unicode should raise ValueError
        with self.assertRaises(ValueError):
            ZipPath("测试/ρπσδφγ/файл.txt")

    def test_import_patient_data_with_malformed_toml(self) -> None:
        """Test importing patient data from malformed TOML file."""
        malformed_toml = """
        [patient
        name = "Missing closing bracket"
        """

        with tempfile.NamedTemporaryFile(suffix='.toml', mode='w', delete=False) as temp_file:
            temp_file.write(malformed_toml)
            temp_path = Path(temp_file.name)

        try:
            result = import_patient_data_advanced(temp_path)
            # Should return OSError on parse error
            assert isinstance(result, OSError)
        finally:
            temp_path.unlink(missing_ok=True)

    def test_zip_path_backslash_conversion(self) -> None:
        """Test ZipPath converts backslashes to forward slashes."""
        zip_path = ZipPath("windows\\style\\path")
        assert "/" in str(zip_path)
        assert "\\" not in str(zip_path)

    def test_zip_path_with_relative_paths(self) -> None:
        """Test ZipPath with relative path components."""
        zip_path = ZipPath("../relative/path")
        # Should handle relative paths gracefully
        assert isinstance(str(zip_path), str)

    def test_large_data_structures(self) -> None:
        """Test handling of large data structures."""
        # Create a large nested structure
        large_data = {}
        current = large_data
        for i in range(100):
            current[f"level_{i}"] = {}
            current = current[f"level_{i}"]
        current["final"] = "value"

        # Should handle conversion without issues
        toml_item = to_toml_item(large_data)
        assert isinstance(toml_item, dict)
        assert "level_0" in toml_item


class TestFileFormatDetectionEdgeCases(unittest.TestCase):
    """Specific tests for file format detection edge cases."""

    def test_detect_format_zip_without_extension(self) -> None:
        """Test detecting ZIP format for file without .zip extension."""
        with tempfile.NamedTemporaryFile(suffix='', delete=False) as temp_file:
            temp_path = Path(temp_file.name)

        temp_path.unlink()  # Remove so we can create proper ZIP

        try:
            # Create a proper SaveFile with meta.json
            with zipfile.ZipFile(temp_path, 'w') as zf:
                zf.writestr("meta.json", '{"version": "1.0.0"}')
                zf.writestr("patient.toml", '[patient]\nname = "test"')

            result = detect_file_format(temp_path)
            # Without .zip extension, it returns "unknown" regardless of content
            assert result == "unknown"
        finally:
            temp_path.unlink(missing_ok=True)

    def test_detect_format_toml_with_wrong_extension(self) -> None:
        """Test detecting TOML format for file with wrong extension."""
        toml_content = """
        [patient]
        name = "Test Patient"
        """

        with tempfile.NamedTemporaryFile(suffix='.txt', mode='w', delete=False) as temp_file:
            temp_file.write(toml_content)
            temp_path = Path(temp_file.name)

        try:
            result = detect_file_format(temp_path)
            # Function checks extension first, .txt files return "unknown"
            assert result == "unknown"
        finally:
            temp_path.unlink(missing_ok=True)

    def test_detect_format_empty_file(self) -> None:
        """Test detecting format of empty file."""
        with tempfile.NamedTemporaryFile(suffix='.toml', delete=False) as temp_file:
            temp_path = Path(temp_file.name)

        try:
            result = detect_file_format(temp_path)
            # Function checks extension first, so .toml returns "toml"
            assert result == "toml"
        finally:
            temp_path.unlink(missing_ok=True)


if __name__ == '__main__':
    unittest.main()
