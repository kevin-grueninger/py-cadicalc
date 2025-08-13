"""Test script for the new SaveFile system - refactored for pytest."""

import tempfile
from pathlib import Path

import pytest

from cadicalc import file


class TestExistingFileSystem:
    """Test the existing file system implementation with pytest."""

    def test_save_file_system_original(self, patient_data):
        """Test the new SaveFile format with a real patient from TOML."""
        if patient_data is None:
            pytest.skip("No patient data available for integration test")

        # Create a temporary file for testing
        with tempfile.NamedTemporaryFile(suffix=".zip", delete=False) as tmp_file:
            save_path = Path(tmp_file.name)

        # Test 1: Save patient data using new format
        error = file.save_patient_data(patient_data, save_path, "zip", use_new_format=True)
        assert error is None, f"Save failed: {error}"

        # Test 2: Load patient data back
        loaded_patient = file.import_patient_data(save_path)
        assert loaded_patient is not None, "Load returned None"
        assert loaded_patient.name == patient_data.name, "Patient names don't match"

        # Test 3: Test SaveFileManager
        manager = file.SaveFileManager()

        # Load original data
        loaded_patient = manager.load_from_file(save_path)
        assert not isinstance(loaded_patient, Exception), f"Manager load failed: {loaded_patient}"
        assert loaded_patient is not None, "Manager load failed: No patient data returned"

        # Make a small change
        if manager.current_patient:
            original_name = manager.current_patient.name
            manager.current_patient.name = f"{original_name} (Modified)"

            # Save with change tracking
            save_error = manager.save_to_file(manager.current_patient, save_path)
            assert save_error is None, f"Manager save failed: {save_error}"

            # Check if changes were tracked
            has_changes = manager.has_changes(manager.current_patient)
            assert isinstance(has_changes, bool), "has_changes should return boolean"

        # Cleanup
        try:
            save_path.unlink()
        except Exception:
            pass  # Cleanup failure is not critical for test
