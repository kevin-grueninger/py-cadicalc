"""Advanced test coverage for cadicalc.file module - Edge Cases and Integration.

This module tests advanced functionality including file format detection,
legacy conversion, and error handling edge cases.
"""
import tempfile
from pathlib import Path
from unittest.mock import MagicMock, patch

from cadicalc.file import (
    convert_legacy_to_savefile,
    detect_file_format,
    import_patient_data_advanced,
    save_patient_data_advanced,
)


class TestFileFormatDetection:
    """Test detect_file_format function."""

    def test_detect_file_format_toml(self) -> None:
        """Test detect_file_format with TOML file."""
        with tempfile.NamedTemporaryFile(suffix='.toml', delete=False) as temp_file:
            temp_file.write(b'[test]\nkey = "value"')
            temp_path = Path(temp_file.name)

        try:
            result = detect_file_format(temp_path)
            assert result == "toml"
        finally:
            temp_path.unlink(missing_ok=True)

    def test_detect_file_format_xlsx(self) -> None:
        """Test detect_file_format with XLSX file."""
        with tempfile.NamedTemporaryFile(suffix='.xlsx', delete=False) as temp_file:
            temp_file.write(b'dummy xlsx content')
            temp_path = Path(temp_file.name)

        try:
            result = detect_file_format(temp_path)
            assert result == "xlsx"
        finally:
            temp_path.unlink(missing_ok=True)

    def test_detect_file_format_zip(self) -> None:
        """Test detect_file_format with ZIP file (SaveFile format)."""
        import zipfile
        
        with tempfile.NamedTemporaryFile(suffix='.zip', delete=False) as temp_file:
            temp_path = Path(temp_file.name)

        temp_path.unlink()  # Remove so we can create proper ZIP

        try:
            # Create a proper SaveFile with meta.json
            with zipfile.ZipFile(temp_path, 'w') as zf:
                zf.writestr("meta.json", '{"version": "1.0.0"}')
                zf.writestr("patient.toml", '[patient]\nname = "test"')
            
            result = detect_file_format(temp_path)
            assert result == "zip"
        finally:
            temp_path.unlink(missing_ok=True)

    def test_detect_file_format_invalid_zip(self) -> None:
        """Test detect_file_format with invalid ZIP file."""
        with tempfile.NamedTemporaryFile(suffix='.zip', delete=False) as temp_file:
            temp_file.write(b'dummy zip content that is not valid zip')
            temp_path = Path(temp_file.name)

        try:
            result = detect_file_format(temp_path)
            assert result == "unknown"
        finally:
            temp_path.unlink(missing_ok=True)

    def test_detect_file_format_nonexistent(self) -> None:
        """Test detect_file_format with non-existent file."""
        result = detect_file_format(Path("nonexistent_file.txt"))
        assert result == "unknown"

    def test_detect_file_format_unsupported(self) -> None:
        """Test detect_file_format with unsupported extension."""
        with tempfile.NamedTemporaryFile(suffix='.txt', delete=False) as temp_file:
            temp_file.write(b'text content')
            temp_path = Path(temp_file.name)

        try:
            result = detect_file_format(temp_path)
            assert result == "unknown"
        finally:
            temp_path.unlink(missing_ok=True)


class TestLegacyConversion:
    """Test convert_legacy_to_savefile function."""

    def test_convert_legacy_to_savefile_success(self) -> None:
        """Test successful legacy to SaveFile conversion."""
        with tempfile.NamedTemporaryFile(suffix='.toml', delete=False) as legacy_file:
            legacy_file.write(b'[patient]\nname = "Test Patient"')
            legacy_path = Path(legacy_file.name)

        with tempfile.NamedTemporaryFile(suffix='.zip', delete=False) as output_file:
            output_path = Path(output_file.name)

        output_path.unlink()  # Remove so SaveFile can create it

        try:
            # Mock the patient import and save functions
            mock_patient = MagicMock()
            
            with patch('cadicalc.file.import_patient_data') as mock_import:
                with patch('cadicalc.file.save_patient_data_advanced') as mock_save:
                    mock_import.return_value = mock_patient
                    mock_save.return_value = None
                    
                    result = convert_legacy_to_savefile(legacy_path, output_path)
                    
                    assert result is None  # Success
                    mock_import.assert_called_once_with(legacy_path)
                    mock_save.assert_called_once_with(mock_patient, output_path, config_data=None)
                    
        finally:
            legacy_path.unlink(missing_ok=True)
            output_path.unlink(missing_ok=True)

    def test_convert_legacy_to_savefile_import_failure(self) -> None:
        """Test legacy conversion when import fails."""
        with tempfile.NamedTemporaryFile(suffix='.toml', delete=False) as legacy_file:
            legacy_path = Path(legacy_file.name)

        try:
            with patch('cadicalc.file.import_patient_data') as mock_import:
                mock_import.return_value = None  # Import failed
                
                result = convert_legacy_to_savefile(legacy_path, Path("output.zip"))
                
                assert isinstance(result, OSError)
                assert "Failed to load legacy patient file" in str(result)
                
        finally:
            legacy_path.unlink(missing_ok=True)

    def test_convert_legacy_to_savefile_import_error(self) -> None:
        """Test legacy conversion when import returns error."""
        with tempfile.NamedTemporaryFile(suffix='.toml', delete=False) as legacy_file:
            legacy_path = Path(legacy_file.name)

        try:
            import_error = OSError("Import failed")
            
            with patch('cadicalc.file.import_patient_data') as mock_import:
                mock_import.return_value = import_error
                
                result = convert_legacy_to_savefile(legacy_path, Path("output.zip"))
                
                assert result is import_error
                
        finally:
            legacy_path.unlink(missing_ok=True)

    def test_convert_legacy_to_savefile_save_failure(self) -> None:
        """Test legacy conversion when save fails."""
        with tempfile.NamedTemporaryFile(suffix='.toml', delete=False) as legacy_file:
            legacy_path = Path(legacy_file.name)

        try:
            mock_patient = MagicMock()
            save_error = OSError("Save failed")
            
            with patch('cadicalc.file.import_patient_data') as mock_import:
                with patch('cadicalc.file.save_patient_data_advanced') as mock_save:
                    mock_import.return_value = mock_patient
                    mock_save.return_value = save_error
                    
                    result = convert_legacy_to_savefile(legacy_path, Path("output.zip"))
                    
                    assert result is save_error
                    
        finally:
            legacy_path.unlink(missing_ok=True)


class TestAdvancedImportExport:
    """Test advanced import/export functionality."""

    def test_import_patient_data_advanced_success(self) -> None:
        """Test successful import_patient_data_advanced."""
        with tempfile.NamedTemporaryFile(suffix='.zip', delete=False) as temp_file:
            temp_path = Path(temp_file.name)

        temp_path.unlink()

        try:
            # Create a mock SaveFile that can be loaded
            mock_patient = MagicMock()
            
            with patch('cadicalc.file.SaveFile') as MockSaveFile:
                mock_save_file = MagicMock()
                mock_save_file.load.return_value = None  # Success
                mock_save_file.is_loaded = True
                mock_save_file.patient_data = mock_patient
                MockSaveFile.return_value = mock_save_file
                
                result = import_patient_data_advanced(temp_path)
                
                assert result is mock_patient
                MockSaveFile.assert_called_once_with(temp_path)
                mock_save_file.load.assert_called_once()

        finally:
            temp_path.unlink(missing_ok=True)

    def test_import_patient_data_advanced_load_error(self) -> None:
        """Test import_patient_data_advanced when SaveFile load fails."""
        with tempfile.NamedTemporaryFile(suffix='.zip', delete=False) as temp_file:
            temp_path = Path(temp_file.name)

        try:
            load_error = OSError("Load failed")
            
            with patch('cadicalc.file.SaveFile') as MockSaveFile:
                mock_save_file = MagicMock()
                mock_save_file.load.return_value = load_error
                MockSaveFile.return_value = mock_save_file
                
                result = import_patient_data_advanced(temp_path)
                
                assert result is load_error

        finally:
            temp_path.unlink(missing_ok=True)

    def test_import_patient_data_advanced_not_loaded(self) -> None:
        """Test import_patient_data_advanced when SaveFile is not loaded."""
        with tempfile.NamedTemporaryFile(suffix='.zip', delete=False) as temp_file:
            temp_path = Path(temp_file.name)

        try:
            with patch('cadicalc.file.SaveFile') as MockSaveFile:
                mock_save_file = MagicMock()
                mock_save_file.load.return_value = None  # No error
                mock_save_file.is_loaded = False  # But not loaded
                MockSaveFile.return_value = mock_save_file
                
                result = import_patient_data_advanced(temp_path)
                
                assert isinstance(result, OSError)
                assert "Failed to load SaveFile" in str(result)

        finally:
            temp_path.unlink(missing_ok=True)

    def test_import_patient_data_advanced_exception(self) -> None:
        """Test import_patient_data_advanced with unexpected exception."""
        with tempfile.NamedTemporaryFile(suffix='.zip', delete=False) as temp_file:
            temp_path = Path(temp_file.name)

        try:
            with patch('cadicalc.file.SaveFile') as MockSaveFile:
                MockSaveFile.side_effect = ValueError("Unexpected error")
                
                result = import_patient_data_advanced(temp_path)
                
                assert isinstance(result, OSError)
                assert "Failed to import SaveFile" in str(result)

        finally:
            temp_path.unlink(missing_ok=True)

    def test_save_patient_data_advanced_success(self) -> None:
        """Test successful save_patient_data_advanced."""
        with tempfile.NamedTemporaryFile(suffix='.zip', delete=False) as temp_file:
            temp_path = Path(temp_file.name)

        temp_path.unlink()

        try:
            mock_patient = MagicMock()
            mock_config = MagicMock()
            
            with patch('cadicalc.file.SaveFile') as MockSaveFile:
                mock_save_file = MagicMock()
                mock_save_file.save.return_value = None  # Success
                MockSaveFile.return_value = mock_save_file
                
                result = save_patient_data_advanced(
                    mock_patient, 
                    temp_path, 
                    config_data=mock_config
                )
                
                assert result is None  # Success
                MockSaveFile.assert_called_once_with(temp_path)
                
                # Verify SaveFile was configured correctly
                assert mock_save_file.patient_data is mock_patient
                assert mock_save_file.config_data is mock_config
                mock_save_file.save.assert_called_once()

        finally:
            temp_path.unlink(missing_ok=True)

    def test_save_patient_data_advanced_save_error(self) -> None:
        """Test save_patient_data_advanced when save fails."""
        with tempfile.NamedTemporaryFile(suffix='.zip', delete=False) as temp_file:
            temp_path = Path(temp_file.name)

        temp_path.unlink()

        try:
            mock_patient = MagicMock()
            save_error = OSError("Save failed")
            
            with patch('cadicalc.file.SaveFile') as MockSaveFile:
                mock_save_file = MagicMock()
                mock_save_file.save.return_value = save_error
                MockSaveFile.return_value = mock_save_file
                
                result = save_patient_data_advanced(mock_patient, temp_path)
                
                assert result is save_error

        finally:
            temp_path.unlink(missing_ok=True)

    def test_save_patient_data_advanced_exception(self) -> None:
        """Test save_patient_data_advanced with unexpected exception."""
        with tempfile.NamedTemporaryFile(suffix='.zip', delete=False) as temp_file:
            temp_path = Path(temp_file.name)

        try:
            mock_patient = MagicMock()
            
            with patch('cadicalc.file.SaveFile') as MockSaveFile:
                MockSaveFile.side_effect = ValueError("Unexpected error")
                
                result = save_patient_data_advanced(mock_patient, temp_path)
                
                assert isinstance(result, OSError)
                assert "Failed to save patient data" in str(result)

        finally:
            temp_path.unlink(missing_ok=True)
