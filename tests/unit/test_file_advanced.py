"""Unit tests for additional file system functions in cadicalc.file module.

This module tests the more complex file system operations including path handling,
change tracking, and configuration saving.
"""

import os
import pytest
import tempfile
from datetime import datetime
from pathlib import Path
from typing import cast
from unittest.mock import MagicMock, patch, mock_open

from cadicalc.file import (
    ZipPath,
    ChangePath,
    ChangeType,
    Change,
    Diff,
    MetaData,
    save_config,
    calculate_patient_diff,
    ChangeUri
)
from cadicalc import config


class TestZipPath:
    """Test the ZipPath class for ZIP archive path handling."""

    def test_zip_path_creation_valid_path(self) -> None:
        """Test creating ZipPath with valid path."""
        path = ZipPath("folder/subfolder/file.txt")
        assert str(path) == "folder/subfolder/file.txt"
        assert isinstance(path, str)

    def test_zip_path_backslash_conversion(self) -> None:
        """Test that backslashes are converted to forward slashes."""
        path = ZipPath("folder\\subfolder\\file.txt")
        assert str(path) == "folder/subfolder/file.txt"

    def test_zip_path_mixed_slashes(self) -> None:
        """Test path with mixed slash types."""
        path = ZipPath("folder\\subfolder/file.txt")
        assert str(path) == "folder/subfolder/file.txt"

    def test_zip_path_invalid_characters(self) -> None:
        """Test ZipPath with invalid characters raises ValueError."""
        # Testing with characters not in ZIP_PATH_ALLOWD_CHARS
        # Note: We need to check what characters are actually invalid
        with pytest.raises(ValueError, match="Invalid characters in path"):
            ZipPath("folder\x00file.txt")  # NULL character should be invalid

    def test_zip_path_repr(self) -> None:
        """Test string representation of ZipPath."""
        path = ZipPath("test/file.txt")
        assert repr(path) == "ZipPath('test/file.txt')"

    def test_zip_path_empty_string(self) -> None:
        """Test ZipPath with empty string."""
        path = ZipPath("")
        assert str(path) == ""

    def test_zip_path_root_path(self) -> None:
        """Test ZipPath with root-like path."""
        path = ZipPath("/file.txt")
        assert str(path) == "/file.txt"


class TestChangePath:
    """Test the ChangePath class for change location tracking."""

    def test_change_path_from_simple_path(self) -> None:
        """Test ChangePath creation from simple path."""
        change_path = ChangePath(cast(ChangeUri, "file.txt"))
        assert change_path.path == "file.txt"
        # String paths are treated as having coordinates, so entire_file is False
        assert change_path.entire_file is False

    def test_change_path_from_path_object(self) -> None:
        """Test ChangePath creation from Path object."""
        path_obj = Path("folder/file.txt")
        change_path = ChangePath(path_obj)
        assert "file.txt" in change_path.path
        assert change_path.entire_file is True

    def test_change_path_from_range_uri(self) -> None:
        """Test ChangePath creation from URI with range."""
        uri = cast(ChangeUri, "file.txt:1:0::5:10")
        change_path = ChangePath(uri)
        assert change_path.path == uri
        assert change_path.entire_file is False

    def test_change_path_repr(self) -> None:
        """Test string representation of ChangePath."""
        change_path = ChangePath(cast(ChangeUri, "test.txt"))
        assert "test.txt" in repr(change_path)
        assert "ChangePath" in repr(change_path)

    def test_change_path_range_entire_file(self) -> None:
        """Test range() method for entire file changes."""
        # Use Path object to create entire_file=True
        path_obj = Path("file.txt")
        change_path = ChangePath(path_obj)
        assert change_path.range() is None

    def test_change_path_range_with_coordinates(self) -> None:
        """Test range() method with specific coordinates."""
        # Format: file:line_from:col_from:line_to:col_to (4 numbers)
        change_path = ChangePath(cast(ChangeUri, "file.txt:1:0:5:10"))
        range_result = change_path.range()
        assert range_result == (1, 0, 5, 10)
        assert range_result == (1, 0, 5, 10)

    def test_change_path_range_invalid_format(self) -> None:
        """Test range() method with invalid range format."""
        change_path = ChangePath(cast(ChangeUri, "file.txt:1:0"))  # Missing end coordinates
        change_path.entire_file = False
        with pytest.raises(AssertionError, match="Invalid range"):
            change_path.range()


class TestChangeTrackingClasses:
    """Test change tracking classes: ChangeType, Change, Diff."""

    def test_change_type_enum_values(self) -> None:
        """Test ChangeType enum has expected values based on actual implementation."""
        # Check that the actual change types exist
        assert hasattr(ChangeType, 'ADD')
        assert hasattr(ChangeType, 'REMOVE') 
        assert hasattr(ChangeType, 'UPDATE')
        
        # Check their values
        assert ChangeType.ADD.value == "add"
        assert ChangeType.REMOVE.value == "remove"
        assert ChangeType.UPDATE.value == "update"

    def test_change_creation(self) -> None:
        """Test Change class instantiation with correct parameters."""
        change_path = ChangePath(cast(ChangeUri, "test.txt"))
        test_date = datetime.now()
        
        change = Change(
            date=test_date,
            type=ChangeType.UPDATE,
            path=change_path
        )
        
        assert change.type == ChangeType.UPDATE
        assert change.path == change_path
        assert change.date == test_date

    def test_change_to_dict(self) -> None:
        """Test Change.to_dict() method."""
        change_path = ChangePath(cast(ChangeUri, "test.txt"))
        test_date = datetime.now()
        
        change = Change(
            date=test_date,
            type=ChangeType.ADD,
            path=change_path
        )
        
        result = change.to_dict()
        assert isinstance(result, dict)
        assert "date" in result
        assert "type" in result
        assert "path" in result
        assert result["type"] == "add"

    def test_diff_creation(self) -> None:
        """Test Diff class instantiation with correct parameters."""
        change_path = ChangePath(cast(ChangeUri, "test.txt"))
        test_date = datetime.now()
        
        change = Change(
            date=test_date,
            type=ChangeType.REMOVE,
            path=change_path
        )
        
        # Use an empty dict to avoid TomlType issues
        diff = Diff(
            date=test_date,
            changes=[change],
            data={}
        )
        
        assert len(diff.changes) == 1
        assert diff.changes[0] == change
        assert diff.date == test_date
        assert diff.data == {}

    def test_metadata_creation(self) -> None:
        """Test MetaData class instantiation with correct parameters."""
        test_date = datetime.now()
        
        metadata = MetaData(
            version="1.0",
            last_updated=test_date,
            creation_date=test_date,
            change_history=None
        )
        
        assert metadata.version == "1.0"
        assert metadata.last_updated == test_date
        assert metadata.creation_date == test_date
        assert metadata.change_history is None


class TestSaveConfig:
    """Test the save_config function."""

    def test_save_config_with_explicit_path(self) -> None:
        """Test saving config to explicit file path."""
        with tempfile.TemporaryDirectory() as temp_dir:
            config_path = os.path.join(temp_dir, "test_config.toml")
            
            # Create a mock config
            mock_config = MagicMock(spec=config.Config)
            mock_config.to_toml.return_value = "[test]\\nvalue = 123"
            
            # Save the config
            save_config(mock_config, config_path)
            
            # Verify file was created and contains expected content
            assert os.path.exists(config_path)
            with open(config_path, 'r') as f:
                content = f.read()
                assert "[test]" in content
                assert "value = 123" in content

    def test_save_config_with_none_path(self) -> None:
        """Test saving config with None path uses default."""
        with tempfile.TemporaryDirectory() as temp_dir:
            # Create a mock config with default_save_path
            mock_config = MagicMock(spec=config.Config)
            mock_config.default_save_path = temp_dir
            mock_config.to_toml.return_value = "[default]\\ntest = true"
            
            # Save the config
            save_config(mock_config, None)
            
            # Verify file was created at default location
            expected_path = os.path.join(temp_dir, "config.toml")
            assert os.path.exists(expected_path)

    def test_save_config_creates_parent_directories(self) -> None:
        """Test that save_config creates parent directories if they don't exist."""
        with tempfile.TemporaryDirectory() as temp_dir:
            nested_path = os.path.join(temp_dir, "nested", "deep", "config.toml")
            
            # Create a mock config
            mock_config = MagicMock(spec=config.Config)
            mock_config.to_toml.return_value = "[nested]\\ndeep = true"
            
            # Save the config (should create nested directories)
            save_config(mock_config, nested_path)
            
            # Verify file and directories were created
            assert os.path.exists(nested_path)
            assert os.path.exists(os.path.dirname(nested_path))

    def test_save_config_without_default_save_path(self) -> None:
        """Test saving config when default_save_path is None."""
        with tempfile.TemporaryDirectory() as temp_dir:
            original_cwd = os.getcwd()
            try:
                os.chdir(temp_dir)
                
                # Create a mock config without default_save_path
                mock_config = MagicMock(spec=config.Config)
                mock_config.default_save_path = None
                mock_config.to_toml.return_value = "[no_default]\\npath = null"
                
                # Save the config
                save_config(mock_config, None)
                
                # Verify file was created in current directory
                expected_path = "config.toml"
                assert os.path.exists(expected_path)
            finally:
                os.chdir(original_cwd)


class TestCalculatePatientDiff:
    """Test the calculate_patient_diff function."""

    def test_calculate_patient_diff_identical_patients(self) -> None:
        """Test diff calculation for identical patients."""
        # Create two identical mock patients
        patient1 = MagicMock()
        patient1.dob = "1990-01-01"
        patient1.name = "Test Patient"
        
        patient2 = MagicMock()
        patient2.dob = "1990-01-01"
        patient2.name = "Test Patient"
        
        # Mock the patients to have identical string representations
        patient1.__str__ = lambda: "Patient(name='Test Patient', dob='1990-01-01')"
        patient2.__str__ = lambda: "Patient(name='Test Patient', dob='1990-01-01')"
        
        diff = calculate_patient_diff(patient1, patient2)
        
        # For identical patients, function returns None (no changes)
        assert diff is None

    def test_calculate_patient_diff_different_patients(self) -> None:
        """Test diff calculation for different patients."""
        # Create two different mock patients
        patient1 = MagicMock()
        patient1.dob = "1990-01-01"
        patient1.name = "Patient One"
        
        patient2 = MagicMock()
        patient2.dob = "1991-01-01"
        patient2.name = "Patient Two"
        
        # Mock different string representations
        patient1.__str__ = lambda: "Patient(name='Patient One', dob='1990-01-01')"
        patient2.__str__ = lambda: "Patient(name='Patient Two', dob='1991-01-01')"
        
        diff = calculate_patient_diff(patient1, patient2)
        
        # Should return a Diff object
        assert isinstance(diff, Diff)
        # With different patients, should have some changes
        assert isinstance(diff.changes, list)

    def test_calculate_patient_diff_identical_mock_patients(self) -> None:
        """Test diff calculation for identical mock patients."""
        # Create two identical mock patients using MagicMock
        from cadicalc import patient
        
        patient1 = MagicMock(spec=patient.Patient)
        patient1.dob = "1990-01-01"
        patient1.name = "Test Patient"
        
        patient2 = MagicMock(spec=patient.Patient)
        patient2.dob = "1990-01-01"
        patient2.name = "Test Patient"
        
        diff = calculate_patient_diff(patient1, patient2)
        
        # For identical patients, function returns None (no changes)
        assert diff is None

    def test_calculate_patient_diff_different_mock_patients(self) -> None:
        """Test diff calculation for different mock patients."""
        # Create two different mock patients
        from cadicalc import patient
        
        patient1 = MagicMock(spec=patient.Patient)
        patient1.dob = "1990-01-01"
        patient1.name = "Patient One"
        
        patient2 = MagicMock(spec=patient.Patient)
        patient2.dob = "1991-01-01"
        patient2.name = "Patient Two"
        
        diff = calculate_patient_diff(patient1, patient2)
        
        # Should return a Diff object
        assert isinstance(diff, Diff)
        # Should have changes list
        assert isinstance(diff.changes, list)
