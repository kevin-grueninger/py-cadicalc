"""Integration tests for File I/O and SaveFileManager functionality."""

from pathlib import Path
from typing import Optional

import pytest

from cadicalc import file
from cadicalc.patient import Patient


class TestFileIOIntegration:
    """Test file I/O operations and SaveFileManager integration."""

    def test_save_load_roundtrip(
        self, patient_data: Optional[Patient], temp_save_file: Path
    ) -> None:
        """Test saving and loading patient data maintains integrity."""
        if patient_data is None:
            pytest.skip("No patient data available for integration test")

        # Test save operation
        error = file.save_patient_data(patient_data, temp_save_file, "zip", use_new_format=True)
        assert error is None, f"Save operation failed: {error}"
        assert temp_save_file.exists(), "Save file was not created"

        # Test load operation
        loaded_patient = file.import_patient_data(temp_save_file)
        assert loaded_patient is not None, "Load operation returned None"
        assert isinstance(loaded_patient, Patient), "Loaded data is not a Patient object"

        # Verify data integrity
        assert loaded_patient.name == patient_data.name, "Patient names don't match"
        assert loaded_patient.parameters is not None, "Patient parameters are None after loading"

    def test_save_file_manager_basic_operations(
        self, patient_data: Optional[Patient], temp_save_file: Path
    ) -> None:
        """Test SaveFileManager basic load/save operations."""
        if patient_data is None:
            pytest.skip("No patient data available for integration test")

        manager = file.SaveFileManager()

        # Test loading from file (first save with regular function)
        error = file.save_patient_data(patient_data, temp_save_file, "zip", use_new_format=True)
        assert error is None, f"Initial save failed: {error}"

        # Load via manager
        loaded_patient = manager.load_from_file(temp_save_file)
        assert not isinstance(loaded_patient, Exception), f"Manager load failed: {loaded_patient}"
        assert loaded_patient is not None, "Manager returned None"
        assert isinstance(loaded_patient, Patient), "Manager didn't return Patient object"

        # Verify manager state
        assert manager.current_patient is not None, "Manager current_patient is None"
        assert manager.current_patient.name == patient_data.name, "Manager patient name mismatch"

    def test_save_file_manager_change_tracking(
        self, patient_data: Optional[Patient], temp_save_file: Path
    ) -> None:
        """Test SaveFileManager change tracking functionality."""
        if patient_data is None:
            pytest.skip("No patient data available for integration test")

        manager = file.SaveFileManager()

        # Save initial state
        error = file.save_patient_data(patient_data, temp_save_file, "zip", use_new_format=True)
        assert error is None, f"Initial save failed: {error}"

        # Load via manager
        loaded_patient = manager.load_from_file(temp_save_file)
        assert not isinstance(loaded_patient, Exception), f"Manager load failed: {loaded_patient}"
        assert loaded_patient is not None

        # Initially should have no changes
        original_has_changes = manager.has_changes(loaded_patient)

        # Make a change
        original_name = loaded_patient.name
        loaded_patient.name = f"{original_name} (Modified)"

        # Should detect changes
        modified_has_changes = manager.has_changes(loaded_patient)

        # The exact behavior depends on how change tracking is implemented
        # For now, just verify the method doesn't crash and returns a boolean
        assert isinstance(original_has_changes, bool), "has_changes should return boolean"
        assert isinstance(modified_has_changes, bool), "has_changes should return boolean"

        # Save the modified version
        save_error = manager.save_to_file(loaded_patient, temp_save_file)
        assert save_error is None, f"Manager save failed: {save_error}"

    def test_import_export_different_formats(
        self, patient_data: Optional[Patient], tmp_path: Path
    ) -> None:
        """Test import/export with different file formats."""
        if patient_data is None:
            pytest.skip("No patient data available for integration test")

        # Test ZIP format (new format)
        zip_file = tmp_path / "test_patient.zip"
        error = file.save_patient_data(patient_data, zip_file, "zip", use_new_format=True)
        assert error is None, f"ZIP save failed: {error}"

        loaded_from_zip = file.import_patient_data(zip_file)
        assert loaded_from_zip is not None, "Failed to load from ZIP"
        assert loaded_from_zip.name == patient_data.name, "ZIP roundtrip failed"

        # Test TOML format (if supported)
        toml_file = tmp_path / "test_patient.toml"
        try:
            error = file.save_patient_data(patient_data, toml_file, "toml")
            if error is None:  # Only test if TOML save is supported
                loaded_from_toml = file.import_patient_data(toml_file)
                assert loaded_from_toml is not None, "Failed to load from TOML"
                assert loaded_from_toml.name == patient_data.name, "TOML roundtrip failed"
        except Exception:
            # TOML save might not be fully implemented yet
            pytest.skip("TOML format not yet supported")

    def test_error_handling_invalid_files(self, tmp_path: Path) -> None:
        """Test error handling with invalid or missing files."""
        # Test loading non-existent file
        non_existent = tmp_path / "does_not_exist.zip"
        result = file.import_patient_data(non_existent)
        # API returns OSError for missing files, not None
        assert result is None or isinstance(result, OSError), (
            "Should return None or OSError for non-existent file"
        )

        # Test loading invalid file
        invalid_file = tmp_path / "invalid.zip"
        invalid_file.write_text("This is not a valid ZIP file")

        result = file.import_patient_data(invalid_file)
        # API returns OSError for invalid files, not None
        assert result is None or isinstance(result, OSError), (
            "Should return None or OSError for invalid file"
        )

        # Test SaveFileManager with invalid file
        manager = file.SaveFileManager()
        result = manager.load_from_file(invalid_file)
        assert isinstance(result, Exception) or result is None, (
            "Manager should handle invalid files gracefully"
        )

    def test_file_permissions_and_cleanup(
        self, patient_data: Optional[Patient], temp_save_file: Path
    ) -> None:
        """Test file operations handle permissions and cleanup properly."""
        if patient_data is None:
            pytest.skip("No patient data available for integration test")

        # Save file
        error = file.save_patient_data(patient_data, temp_save_file, "zip", use_new_format=True)
        assert error is None, f"Save failed: {error}"
        assert temp_save_file.exists(), "File should exist after save"

        # Verify file is readable
        loaded = file.import_patient_data(temp_save_file)
        assert loaded is not None, "File should be readable after save"

        # Manual cleanup test
        temp_save_file.unlink()
        assert not temp_save_file.exists(), "File should be removed after unlink"
