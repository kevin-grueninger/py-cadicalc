"""Test for improved error handling in TOML parsing."""

import pytest

from cadicalc.patient.medical_data import Diuretics


def test_diuretics_detects_wrong_data_structure():
    """Test that Diuretics.from_toml detects when AntiplateletTherapy data is passed."""
    # Create data that looks like AntiplateletTherapy
    wrong_data = {
        "aspirin_plus_dual_antiplatelet": "",
        "aspirin_plus_low_dose_doac": "",
        "aspirin": "",
        "marcumar_falithrom": "",
    }

    with pytest.raises(ValueError) as excinfo:
        # This should fail with a helpful error message
        Diuretics.from_toml(wrong_data)

    error_message = str(excinfo.value)
    assert "Missing required fields" in error_message
    assert "This appears to be AntiplateletTherapy data" in error_message


if __name__ == "__main__":
    # Run the test directly
    test_diuretics_detects_wrong_data_structure()
    print("Test passed successfully!")
