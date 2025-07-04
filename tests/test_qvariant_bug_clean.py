"""Tests for QVariant serialization bug in the new file system.

This test suite specifically addresses the issue where numeric fields from QML
are incorrectly serialized as QVariant objects instead of native Python types.
"""

import tempfile
import zipfile
from pathlib import Path
from typing import Any, Dict, Generator

import pytest
import tomlkit

from cadicalc.country import Region
from cadicalc.file import SaveFile, save_patient_data_advanced
from cadicalc.gui.convert import dict_to_data
from cadicalc.patient import (
    BloodPressure,
    Cholesterol,
    Dob,
    Height,
    Parameters,
    Patient,
    Sex,
    Weight,
)
from cadicalc.patient.medical_data.demographics import Date


@pytest.fixture
def temp_dir() -> Generator[Path, None, None]:
    """Create a temporary directory for test files."""
    with tempfile.TemporaryDirectory() as tmp_dir:
        yield Path(tmp_dir)


@pytest.fixture
def sample_patient_with_numeric_fields() -> Patient:
    """Create a patient with numeric fields that could become QVariants."""
    from cadicalc.file import import_patient_data

    # Load from the working dummy patient data
    test_patient = import_patient_data("dummy_patient.toml")
    if isinstance(test_patient, Patient):
        # Update some numeric fields to test specific values
        test_patient.parameters.height = Height(180)
        test_patient.parameters.weight = Weight(75)  # Weight must be int
        test_patient.parameters.blood_pressure = BloodPressure(systolic=120, diastolic=80)
        test_patient.parameters.cholesterol = Cholesterol(hdl=1.2, ldl=3.4, total=4.6)
        return test_patient

    # Fallback if import fails - this shouldn't happen in normal testing
    raise RuntimeError("Could not load dummy patient data for testing")


@pytest.fixture
def qml_style_data() -> Dict[str, Any]:
    """Mock QML-style data structure as it would come from the GUI in unified format."""
    return {
        "height": {"value": 180, "qt_type": "int"},
        "weight": {"value": 75.5, "qt_type": "double"},
        "blood_pressure": {
            "qt_type": "BloodPressure",
            "dict": {
                "systolic": {"value": 120, "qt_type": "int"},
                "diastolic": {"value": 80, "qt_type": "int"},
            },
        },
    }


def detect_qvariant_objects(data: Any) -> bool:
    """Recursively check for QVariant-like objects in data."""
    if isinstance(data, dict):
        # Check if this looks like a QVariant object
        if "value" in data and "qt_type" in data:
            return True
        # Check nested structures
        return any(detect_qvariant_objects(v) for v in data.values())
    elif isinstance(data, (list, tuple)):
        return any(detect_qvariant_objects(item) for item in data)
    return False


class TestQVariantDetection:
    """Test detection of QVariant objects in patient data."""

    def test_detect_qvariant_structures(self) -> None:
        """Test that we can detect QVariant-like objects."""
        qvariant_data = {
            "height": {"value": 180, "qt_type": "int"},
            "weight": {"value": 75.5, "qt_type": "double"},
        }
        assert detect_qvariant_objects(qvariant_data)

        # Clean data should not trigger detection
        clean_data = {"height": 180, "weight": 75.5}
        assert not detect_qvariant_objects(clean_data)


class TestQMLDataConversion:
    """Test conversion from QML-style data to Python natives."""

    def test_simple_numeric_conversion(self, qml_style_data: Dict[str, Any]) -> None:
        """Test that dict_to_data properly converts QML numeric fields."""
        height_data = qml_style_data["height"]
        converted_height = dict_to_data(height_data)
        assert converted_height == 180
        assert isinstance(converted_height, int)

        weight_data = qml_style_data["weight"]
        converted_weight = dict_to_data(weight_data)
        assert abs(converted_weight - 75.5) < 1e-6  # Proper float comparison
        assert isinstance(converted_weight, float)

    def test_blood_pressure_conversion(self, qml_style_data: Dict[str, Any]) -> None:
        """Test conversion of BloodPressure with nested numeric fields."""
        bp_data = qml_style_data["blood_pressure"]
        converted_bp = dict_to_data(bp_data, expected_type=BloodPressure)

        assert isinstance(converted_bp, BloodPressure)
        assert converted_bp.systolic == 120
        assert converted_bp.diastolic == 80
        assert isinstance(converted_bp.systolic, int)
        assert isinstance(converted_bp.diastolic, int)


class TestSerializationRoundTrip:
    """Test complete save/load cycle to ensure no QVariant pollution."""

    def test_save_load_preserves_types(
        self, temp_dir: Path, sample_patient_with_numeric_fields: Patient
    ) -> None:
        """Test that saving and loading preserves Python numeric types."""
        save_path = temp_dir / "test_patient.zip"

        # Save the patient
        error = save_patient_data_advanced(sample_patient_with_numeric_fields, save_path)
        assert error is None, "Saving should succeed"

        # Load the patient back
        save_file = SaveFile(save_path)
        load_error = save_file.load()
        assert load_error is None, "Loading should succeed"

        loaded_patient = save_file.patient_data
        assert loaded_patient is not None

        # Verify all numeric fields are native Python types
        params = loaded_patient.parameters

        # Check height (int)
        assert isinstance(params.height, int), f"Height should be int, got {type(params.height)}"
        assert params.height == 180

        # Check weight (int)
        assert isinstance(params.weight, int), f"Weight should be int, got {type(params.weight)}"
        assert params.weight == 75

        # Check BloodPressure fields
        assert isinstance(params.blood_pressure.systolic, int)
        assert isinstance(params.blood_pressure.diastolic, int)
        assert params.blood_pressure.systolic == 120
        assert params.blood_pressure.diastolic == 80

        # Check Cholesterol fields
        assert isinstance(params.cholesterol.hdl, float)
        assert isinstance(params.cholesterol.ldl, float)
        assert isinstance(params.cholesterol.total, float)
        assert abs(params.cholesterol.hdl - 1.2) < 1e-6
        assert abs(params.cholesterol.ldl - 3.4) < 1e-6
        assert abs(params.cholesterol.total - 4.6) < 1e-6

    def test_no_qvariant_artifacts_in_saved_file(
        self, temp_dir: Path, sample_patient_with_numeric_fields: Patient
    ) -> None:
        """Test that the saved TOML file contains no QVariant artifacts."""
        save_path = temp_dir / "test_patient.zip"

        # Save the patient
        error = save_patient_data_advanced(sample_patient_with_numeric_fields, save_path)
        assert error is None, "Saving should succeed"

        # Extract and examine the patient.toml file
        with zipfile.ZipFile(save_path, "r") as zf:
            with zf.open("patient.toml") as f:
                toml_content = f.read().decode("utf-8")

        # Check that the TOML content doesn't contain QVariant artifacts
        assert "QVariant" not in toml_content
        assert "qt_type" not in toml_content

        # Parse the TOML and verify clean structure
        parsed_toml = tomlkit.parse(toml_content)

        # Verify no QVariant artifacts in the parsed structure
        assert not detect_qvariant_objects(parsed_toml)


class TestQVariantBugSimulation:
    """Test simulation of the actual QVariant contamination scenario."""

    def test_contaminated_data_handling(self, temp_dir: Path) -> None:
        """Test how the system handles contaminated QVariant-like data."""
        # Create a patient with intentionally contaminated QVariant-like data
        # This simulates what happens when QML objects don't get properly converted

        contaminated_parameters = Parameters.__new__(Parameters)  # Bypass normal construction

        # Set required fields normally
        contaminated_parameters.dob = Dob(Date(2000, 1, 1))
        contaminated_parameters.sex = Sex.Male
        contaminated_parameters.region = Region.Americas

        # These fields simulate QVariant contamination
        # In the real bug, these would be dict objects instead of native types
        contaminated_parameters.height = {"value": 180, "qt_type": "int"}  # Should be int(180)
        contaminated_parameters.weight = {
            "value": 75.5,
            "qt_type": "double",
        }  # Should be float(75.5)

        contaminated_patient = Patient(
            name="Contaminated Patient", parameters=contaminated_parameters
        )

        save_path = temp_dir / "contaminated_patient.zip"

        # The save operation should either:
        # 1. Fail with a clear error (preferred for contaminated data)
        # 2. Succeed by cleaning the data during serialization
        try:
            error = save_patient_data_advanced(contaminated_patient, save_path)

            if error is None:
                # If save succeeded, verify the data was cleaned
                with zipfile.ZipFile(save_path, "r") as zf:
                    with zf.open("patient.toml") as f:
                        toml_content = f.read().decode("utf-8")

                # The saved content should not contain QVariant artifacts
                assert "qt_type" not in toml_content
                assert '"value"' not in toml_content.replace("value = ", "")

                # Verify the structure is clean
                parsed_toml = tomlkit.parse(toml_content)
                assert not detect_qvariant_objects(parsed_toml)
            else:
                # If save failed, that's acceptable for contaminated data
                pytest.skip("Save failed as expected with contaminated data")

        except Exception as e:
            # If an exception occurred, check if it's QVariant-related
            if "QVariant" in str(e) or "qt_type" in str(e):
                pytest.fail(f"Serialization failed due to QVariant contamination: {e}")
            else:
                # Other exceptions might be expected (validation errors, etc.)
                raise


if __name__ == "__main__":
    pytest.main([__file__, "-v"])
