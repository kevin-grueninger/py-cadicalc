"""Focused tests for import_patient_data function and SaveFile class.

This module provides focused testing of critical functionality with simplified mocking
to avoid complex Path object manipulation issues.
"""
import tempfile
from pathlib import Path
from unittest.mock import MagicMock, patch

from cadicalc import patient
from cadicalc.file import SaveFile, import_patient_data


class TestImportPatientDataFocused:
    """Focused tests for the import_patient_data function."""

    def test_import_toml_success(self):
        """Test successful TOML file import with real file."""
        with tempfile.NamedTemporaryFile(suffix='.toml', delete=False, mode='w') as temp_file:
            temp_file.write('[patient]\nname = "Test Patient"')
            temp_path = Path(temp_file.name)
        
        try:
            with patch.object(patient.Patient, 'from_toml') as mock_from_toml:
                mock_patient = MagicMock()
                mock_from_toml.return_value = mock_patient
                
                result = import_patient_data(temp_path)
                
                mock_from_toml.assert_called_once()
                assert result == mock_patient
        finally:
            temp_path.unlink(missing_ok=True)

    def test_import_toml_parsing_error(self):
        """Test TOML import with malformed content."""
        with tempfile.NamedTemporaryFile(suffix='.toml', delete=False, mode='w') as temp_file:
            temp_file.write('invalid toml content [[[')
            temp_path = Path(temp_file.name)
        
        try:
            result = import_patient_data(temp_path)
            
            assert isinstance(result, OSError)
            assert "Failed to parse file" in str(result)
        finally:
            temp_path.unlink(missing_ok=True)

    def test_import_nonexistent_file(self):
        """Test import with non-existent file."""
        test_path = Path("nonexistent.toml")
        
        result = import_patient_data(test_path)
        
        assert result is None  # Function returns None for missing files

    def test_import_unsupported_extension(self):
        """Test import with unsupported file extension."""
        with tempfile.NamedTemporaryFile(suffix='.txt', delete=False, mode='w') as temp_file:
            temp_file.write('some content')
            temp_path = Path(temp_file.name)
        
        try:
            result = import_patient_data(temp_path)
            
            assert result is None  # Function returns None for unsupported formats
        finally:
            temp_path.unlink(missing_ok=True)


class TestSaveFileFocused:
    """Focused tests for the SaveFile class."""

    def test_save_file_init_nonexistent(self):
        """Test SaveFile initialization with non-existent file."""
        save_file = SaveFile(Path("nonexistent.zip"))
        
        assert save_file.save_path == Path("nonexistent.zip")
        assert save_file.meta_data is None
        assert save_file.patient_data is None
        assert len(save_file.config_files) == 0
        assert len(save_file.resource_files) == 0
        assert not save_file.is_loaded

    def test_save_file_init_with_path_object(self):
        """Test SaveFile initialization with Path object."""
        test_path = Path("test.zip")
        save_file = SaveFile(test_path)
        
        assert save_file.save_path == test_path
        assert not save_file.is_loaded

    def test_save_file_save_no_patient_data(self):
        """Test SaveFile save with no patient data."""
        save_file = SaveFile(Path("test.zip"))
        
        result = save_file.save()
        
        assert isinstance(result, OSError)
        assert "No patient data to save" in str(result)

    def test_save_file_load_nonexistent_file(self):
        """Test SaveFile load with non-existent file."""
        save_file = SaveFile(Path("nonexistent.zip"))
        
        result = save_file.load()
        
        assert isinstance(result, OSError)
        assert "not found" in str(result)
        assert not save_file.is_loaded

    def test_save_file_close(self):
        """Test SaveFile close operation."""
        save_file = SaveFile(Path("test.zip"))
        save_file.is_loaded = True
        save_file.meta_data = MagicMock()
        save_file.patient_data = MagicMock()
        save_file.config_files = [MagicMock()]
        save_file.resource_files = {"test": MagicMock()}
        save_file.data_diff = [MagicMock()]
        
        save_file.close()
        
        assert not save_file.is_loaded
        assert save_file.meta_data is None
        assert save_file.patient_data is None
        assert len(save_file.config_files) == 0
        assert len(save_file.resource_files) == 0
        assert len(save_file.data_diff) == 0
        assert save_file.save_path == Path("")

    def test_save_file_get_diff_not_found(self):
        """Test SaveFile get_diff when diff not found."""
        from datetime import datetime
        
        save_file = SaveFile(Path("test.zip"))
        save_file.data_diff = []
        
        result = save_file.get_diff(date=datetime.now(), name=None, change=None)
        
        assert result is None


class TestSaveFileActualFunctionality:
    """Tests for SaveFile with real file operations."""

    def test_save_file_save_with_patient_data(self):
        """Test SaveFile save with patient data."""
        with tempfile.NamedTemporaryFile(suffix='.zip', delete=False) as temp_file:
            temp_path = Path(temp_file.name)
        
        temp_path.unlink()  # Remove the file so SaveFile can create it
        
        try:
            save_file = SaveFile(temp_path)
            
            # Create mock patient data
            mock_patient = MagicMock()
            mock_toml_doc = MagicMock()
            mock_toml_doc.as_string.return_value = "test toml content"
            mock_patient.as_toml.return_value = mock_toml_doc
            
            save_file.patient_data = mock_patient
            
            with patch('cadicalc.__version__', '1.0.0'):
                result = save_file.save()
            
            assert result is None  # Success case
            assert temp_path.exists()
            
        finally:
            temp_path.unlink(missing_ok=True)

    def test_save_file_load_corrupted_zip(self):
        """Test SaveFile load with corrupted ZIP file."""
        with tempfile.NamedTemporaryFile(suffix='.zip', delete=False) as temp_file:
            temp_path = Path(temp_file.name)
            # Write invalid ZIP content
            temp_file.write(b"This is not a valid ZIP file")
        
        try:
            save_file = SaveFile(temp_path)
            
            result = save_file.load()
            
            assert isinstance(result, OSError)
            assert not save_file.is_loaded
            
        finally:
            temp_path.unlink(missing_ok=True)
