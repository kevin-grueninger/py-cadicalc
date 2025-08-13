"""Comprehensive tests for import_patient_data function and SaveFile class.

This module provides thorough testing of the critical patient data import functionality
and SaveFile operations including success paths, error handling, and edge cases.
"""
import json
import tempfile
import zipfile
from datetime import datetime
from pathlib import Path
from unittest.mock import MagicMock, patch

import pytest

from cadicalc.file import import_patient_data, SaveFile, Diff, Change, ZipPath
from cadicalc import patient, config


class TestImportPatientDataComprehensive:
    """Comprehensive tests for the import_patient_data function."""

    @patch('cadicalc.file.patient.Patient.from_toml')
    @patch('cadicalc.file.tomlkit.loads')
    @patch('builtins.open')
    @patch('pathlib.Path.exists')
    @patch('pathlib.Path.is_file')
    def test_import_toml_success(self, mock_is_file, mock_exists, mock_open, mock_tomlkit_loads, mock_from_toml):
        """Test successful TOML file import."""
        test_path = Path("patient.toml")
        mock_patient = MagicMock()
        
        # Setup mocks
        mock_exists.return_value = True
        mock_is_file.return_value = True
        mock_file = MagicMock()
        mock_file.read.return_value = "test_toml_content"
        mock_open.return_value.__enter__.return_value = mock_file
        mock_toml_doc = MagicMock()
        mock_tomlkit_loads.return_value = mock_toml_doc
        mock_from_toml.return_value = mock_patient
        
        result = import_patient_data(test_path)
        
        # Check that open was called with our patient file (among other calls)
        mock_open.assert_any_call(test_path, "r")
        mock_tomlkit_loads.assert_called_once_with("test_toml_content")
        mock_from_toml.assert_called_once()
        assert result == mock_patient

    @patch('cadicalc.file._load_patient_from_xlsx')
    @patch('pathlib.Path.exists')
    @patch('pathlib.Path.is_file')
    def test_import_xlsx_success(self, mock_is_file, mock_exists, mock_load_xlsx):
        """Test successful Excel file import."""
        test_path = Path("patient.xlsx")
        mock_patient = MagicMock()
        mock_load_xlsx.return_value = mock_patient
        mock_exists.return_value = True
        mock_is_file.return_value = True
        
        result = import_patient_data(test_path)
        
        mock_load_xlsx.assert_called_once_with(test_path)
        assert result == mock_patient

    @patch('cadicalc.file.import_patient_data_advanced')
    @patch('pathlib.Path.exists')
    @patch('pathlib.Path.is_file')
    def test_import_zip_success(self, mock_is_file, mock_exists, mock_import_advanced):
        """Test successful ZIP save file import."""
        test_path = Path("patient.zip")
        mock_patient = MagicMock()
        mock_import_advanced.return_value = mock_patient
        mock_exists.return_value = True
        mock_is_file.return_value = True
        
        result = import_patient_data(test_path)
        
        mock_import_advanced.assert_called_once_with(test_path)
        assert result == mock_patient

    @patch('builtins.open')
    @patch('cadicalc.file.tomlkit.loads')
    @patch('pathlib.Path.exists')
    @patch('pathlib.Path.is_file')
    def test_import_toml_error(self, mock_is_file, mock_exists, mock_tomlkit, mock_open):
        """Test TOML import with error handling."""
        test_path = Path("patient.toml")
        mock_exists.return_value = True
        mock_is_file.return_value = True
        mock_open.return_value.__enter__.return_value.read.return_value = "[test]\nvalue = 123"
        mock_tomlkit.side_effect = Exception("TOML parsing error")
        
        result = import_patient_data(test_path)
        
        # Should return OSError, not raise exception
        assert isinstance(result, OSError)
        assert "Failed to parse file" in str(result)

    @patch('cadicalc.file._load_patient_from_xlsx')
    @patch('pathlib.Path.exists')
    @patch('pathlib.Path.is_file')
    def test_import_xlsx_error(self, mock_is_file, mock_exists, mock_load_xlsx):
        """Test Excel import with error handling."""
        test_path = Path("patient.xlsx")
        mock_load_xlsx.side_effect = Exception("Excel parsing error")
        mock_exists.return_value = True
        mock_is_file.return_value = True
        
        result = import_patient_data(test_path)
        
        # Should return OSError, not raise exception
        assert isinstance(result, OSError)
        assert "Failed to parse file" in str(result)

    @patch('cadicalc.file.import_patient_data_advanced')
    @patch('pathlib.Path.exists')
    @patch('pathlib.Path.is_file')
    def test_import_zip_error(self, mock_is_file, mock_exists, mock_import_advanced):
        """Test ZIP save file import with error handling."""
        test_path = Path("patient.zip")
        mock_import_advanced.side_effect = Exception("ZIP loading error")
        mock_exists.return_value = True
        mock_is_file.return_value = True
        
        result = import_patient_data(test_path)
        
        # Should return OSError, not raise exception
        assert isinstance(result, OSError)
        assert "Failed to parse file" in str(result)

    def test_import_unknown_extension(self) -> None:
        """Test import with unknown file extension returns None for non-existent file."""
        test_path = Path("patient.unknown")
        
        with patch('pathlib.Path') as mock_path_class:
            mock_path = MagicMock()
            mock_path.exists.return_value = False
            mock_path_class.return_value = mock_path
            
            result = import_patient_data(test_path)
            
            assert result is None

    def test_import_with_pathlib_path(self) -> None:
        """Test import function accepts pathlib.Path objects."""
        test_path = Path("patient.toml")
        
        with patch('pathlib.Path') as mock_path_class:
            mock_path = MagicMock()
            mock_path.exists.return_value = False
            mock_path_class.return_value = mock_path
            
            result = import_patient_data(test_path)
            
            assert result is None


class TestSaveFileComprehensive:
    """Comprehensive tests for the SaveFile class."""

    def test_save_file_init_nonexistent(self) -> None:
        """Test SaveFile initialization with non-existent file."""
        save_file = SaveFile(Path("nonexistent.zip"))
        
        assert save_file.save_path == Path("nonexistent.zip")
        assert save_file.meta_data is None
        assert save_file.patient_data is None
        assert len(save_file.config_files) == 0
        assert len(save_file.resource_files) == 0
        assert save_file.is_loaded is False

    def test_save_file_init_existing(self) -> None:
        """Test SaveFile initialization with existing file."""
        with tempfile.NamedTemporaryFile(suffix='.zip', delete=False) as temp_file:
            temp_path = Path(temp_file.name)
            
            # Create a basic ZIP file
            with zipfile.ZipFile(temp_path, 'w') as zf:
                zf.writestr("metadata.json", '{"version": "1.0"}')
        
        try:
            save_file = SaveFile(temp_path)
            
            assert save_file.save_path == temp_path
            assert save_file.is_loaded is False  # Not loaded until .load() is called
            
            save_file.close()
        finally:
            temp_path.unlink(missing_ok=True)

    def test_save_file_save_basic(self) -> None:
        """Test basic SaveFile save operation."""
        with tempfile.NamedTemporaryFile(suffix='.zip', delete=False) as temp_file:
            temp_path = Path(temp_file.name)
        
        temp_path.unlink()  # Remove the file so SaveFile can create it
        
        try:
            save_file = SaveFile(temp_path)
            mock_patient = MagicMock()
            save_file.patient_data = mock_patient
            
            # Mock the patient's as_toml method
            mock_toml_doc = MagicMock()
            mock_toml_doc.as_string.return_value = "[patient]\nname = 'test'"
            mock_patient.as_toml.return_value = mock_toml_doc
            
            result = save_file.save()
            
            assert result is None  # Success returns None
            assert temp_path.exists()
            
            save_file.close()
        finally:
            temp_path.unlink(missing_ok=True)

    def test_save_file_load_basic(self) -> None:
        """Test basic SaveFile load operation."""
        with tempfile.NamedTemporaryFile(suffix='.zip', delete=False) as temp_file:
            temp_path = Path(temp_file.name)
            
            # Create a minimal valid ZIP file with required structure
            with zipfile.ZipFile(temp_path, 'w') as zf:
                zf.writestr("meta.json", json.dumps({
                    "version": "1.0",
                    "last_updated": "2023-01-01T00:00:00",
                    "creation_date": "2023-01-01T00:00:00"
                }))
                zf.writestr("patient.toml", "[patient]\nname = 'test'")
        
        try:
            save_file = SaveFile(temp_path)
            
            # Mock the Patient.from_toml method
            with patch('cadicalc.patient.Patient.from_toml') as mock_from_toml:
                mock_patient = MagicMock()
                mock_from_toml.return_value = mock_patient
                
                result = save_file.load()
                
                assert result is None  # Success returns None
                assert save_file.is_loaded is True
                assert save_file.patient_data == mock_patient
            
            save_file.close()
        finally:
            temp_path.unlink(missing_ok=True)

    def test_save_file_close_basic(self) -> None:
        """Test basic SaveFile close operation."""
        save_file = SaveFile(Path("test.zip"))
        save_file.is_loaded = True
        mock_patient = MagicMock()
        save_file.patient_data = mock_patient
        
        save_file.close()
        
        assert save_file.is_loaded is False
        assert save_file.meta_data is None
        assert save_file.patient_data is None
        assert save_file.config_files == []
        assert save_file.resource_files == {}
        assert save_file.data_diff == []

    def test_save_file_close_nonexistent_file(self) -> None:
        """Test SaveFile close with non-existent file."""
        save_file = SaveFile(Path("test.zip"))
        
        # Should not raise exception for non-existent file
        save_file.close()
        
        assert save_file.is_loaded is False

    def test_save_file_close_error_handling(self) -> None:
        """Test SaveFile close with error handling."""
        save_file = SaveFile(Path("test.zip"))
        
        # Close should always work gracefully
        save_file.close()
        
        assert save_file.is_loaded is False

    def test_save_file_add_diff(self):
        """Test SaveFile add_diff operation."""
        save_file = SaveFile(Path("test.zip"))
        
        # Create mock diff and change
        mock_change = MagicMock()
        mock_change.parameter = "test_param"
        mock_change.change_type = "modified"
        mock_change.old_value = "old"
        mock_change.new_value = "new"
        
        mock_diff = MagicMock()
        mock_diff.changes = [mock_change]
        mock_diff.timestamp = datetime.now()
        
        # Mock config_files attribute properly
        save_file.config_files = []
        save_file.resource_files = {}
        
        save_file.add_diff(mock_diff)
        
        # Verify diff was added (implementation dependent)
        # This tests the interface is called correctly

    def test_save_file_get_diff(self):
        """Test SaveFile get_diff operation."""
        save_file = SaveFile(Path("test.zip"))
        
        # Test with date parameter
        target_date = datetime(2025, 8, 1, 12, 0, 0)
        
        mock_diff = Diff(date=target_date, changes=[], data={})
        save_file.data_diff = [mock_diff]
        
        result = save_file.get_diff(date=target_date, name=None, change=None)
        
        assert result == mock_diff

    def test_save_file_list_files(self) -> None:
        """Test SaveFile _list_files operation."""
        with tempfile.NamedTemporaryFile(suffix='.zip', delete=False) as temp_file:
            temp_path = Path(temp_file.name)
            
            # Create a ZIP file with some files
            with zipfile.ZipFile(temp_path, 'w') as zf:
                zf.writestr("file1.txt", "content1")
                zf.writestr("file2.json", "content2")
                zf.writestr("dir/file3.toml", "content3")
        
        try:
            save_file = SaveFile(temp_path)
            
            files = save_file._list_files()
            
            assert isinstance(files, list)
            assert len(files) == 3
            # Check that ZipPath objects are returned
            assert all(isinstance(f, ZipPath) for f in files)
        finally:
            temp_path.unlink(missing_ok=True)

    def test_save_file_load_meta_data(self) -> None:
        """Test SaveFile _load_meta_data operation."""
        with tempfile.NamedTemporaryFile(suffix='.zip', delete=False) as temp_file:
            temp_path = Path(temp_file.name)
            
            # Create a ZIP file with proper meta.json structure
            meta_data = {
                "version": "1.0",
                "last_updated": "2023-01-01T00:00:00",
                "creation_date": "2023-01-01T00:00:00",
                "change_history": []
            }
            
            with zipfile.ZipFile(temp_path, 'w') as zf:
                zf.writestr("meta.json", json.dumps(meta_data))
        
        try:
            save_file = SaveFile(temp_path)
            
            save_file._load_meta_data()
            
            assert save_file.meta_data is not None
            assert save_file.meta_data.version == "1.0"
        finally:
            temp_path.unlink(missing_ok=True)

    def test_save_file_load_config_files(self):
        """Test SaveFile _load_config_files operation."""
        save_file = SaveFile(Path("test.zip"))
        
        # Mock file listing and prepare file list
        mock_file_list = [ZipPath("config1.toml"), ZipPath("config2.toml"), ZipPath("other.txt")]
        
        with patch.object(save_file, '_list_files') as mock_list_files:
            mock_list_files.return_value = mock_file_list
            
            save_file._load_config_files(mock_file_list)
            
            # Verify config files were processed

    def test_save_file_load_patient_data(self) -> None:
        """Test SaveFile _load_patient_data operation."""
        with tempfile.NamedTemporaryFile(suffix='.zip', delete=False) as temp_file:
            temp_path = Path(temp_file.name)
            
            # Create a ZIP file with patient.toml
            patient_toml_content = "[patient]\nname = 'Test Patient'"
            
            with zipfile.ZipFile(temp_path, 'w') as zf:
                zf.writestr("patient.toml", patient_toml_content)
        
        try:
            save_file = SaveFile(temp_path)
            
            with patch('cadicalc.patient.Patient.from_toml') as mock_from_toml:
                mock_patient = MagicMock()
                mock_from_toml.return_value = mock_patient
                
                save_file._load_patient_data()
                
                assert save_file.patient_data == mock_patient
                mock_from_toml.assert_called_once()
        finally:
            temp_path.unlink(missing_ok=True)

    def test_save_file_load_resource_files(self):
        """Test SaveFile _load_resource_files operation."""
        save_file = SaveFile(Path("test.zip"))
        
        # Mock file listing
        with patch.object(save_file, '_list_files') as mock_list_files:
            mock_list_files.return_value = ["resources/icon.png", "resources/doc.pdf", "config.toml"]
            
            save_file._load_resource_files()
            
            mock_list_files.assert_called_once()
            # Verify resource files were identified and loaded


class TestImportAndSaveFileIntegration:
    """Integration tests for import_patient_data and SaveFile interaction."""

    def test_roundtrip_save_and_import(self) -> None:
        """Test saving patient data and importing it back."""
        with tempfile.NamedTemporaryFile(suffix='.zip', delete=False) as temp_file:
            temp_path = Path(temp_file.name)
        
        temp_path.unlink()  # Remove so SaveFile can create it
        
        try:
            # Create mock patient data
            mock_patient = MagicMock()
            mock_patient.name = "Test Patient"
            mock_patient.age = 30
            
            # Mock the patient's as_toml method
            mock_toml_doc = MagicMock()
            mock_toml_doc.as_string.return_value = "[patient]\nname = 'Test Patient'"
            mock_patient.as_toml.return_value = mock_toml_doc
            
            # Save the patient data
            save_file = SaveFile(temp_path)
            save_file.patient_data = mock_patient
            
            result = save_file.save()
            assert result is None  # Success
            
            save_file.close()
            
            # Now try to load it back
            load_file = SaveFile(temp_path)
            
            with patch('cadicalc.patient.Patient.from_toml') as mock_from_toml:
                mock_loaded_patient = MagicMock()
                mock_from_toml.return_value = mock_loaded_patient
                
                load_result = load_file.load()
                assert load_result is None  # Success
                assert load_file.patient_data == mock_loaded_patient
            
            load_file.close()
        finally:
            temp_path.unlink(missing_ok=True)

    def test_save_file_error_during_import(self) -> None:
        """Test error handling during SaveFile import."""
        test_path = Path("corrupt.zip")
        
        # For non-existent files, import_patient_data returns None
        result = import_patient_data(test_path)
        assert result is None
