"""Tests for QVariant serialization bug in the new file system.

This test suite specifically addresses the issue where numeric fields from QML
are incorrectly serialized as QVariant objects instead of native Python types
when saving patient data to ZIP files.

The tests verify:
1. Detection of QVariant objects in serialized data
2. Proper conversion from QML-style data structures to Python natives
3. Round-trip integrity (save → load → verify types)
4. Prevention of QVariant pollution in saved files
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
from cadicalc.gui.models import PatientDataModel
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

# Add tolerance for floating point comparisons
FLOAT_TOLERANCE = 1e-6


@pytest.fixture
def temp_dir() -> Generator[Path, None, None]:
    """Create a temporary directory for test files."""
    with tempfile.TemporaryDirectory() as tmp_dir:
        yield Path(tmp_dir)


@pytest.fixture
def sample_patient_with_numeric_fields() -> Patient:
    """Create a patient with numeric fields that could become QVariants."""
    # Use existing dummy patient and modify numeric fields for testing
    from cadicalc.file import import_patient_data

    test_patient = import_patient_data("dummy_patient.toml")
    if isinstance(test_patient, Patient):
        # Modify some numeric fields to ensure we test the specific types we care about
        test_patient.parameters.height = Height(180)  # int
        test_patient.parameters.weight = Weight(75)  # int (Weight is a NewType based on int)
        test_patient.parameters.blood_pressure = BloodPressure(systolic=120, diastolic=80)
        test_patient.parameters.cholesterol = Cholesterol(hdl=1.2, ldl=3.4, total=4.6)
        return test_patient

    # If dummy patient fails, raise an error since we need a complete patient for testing
    raise RuntimeError("Could not load dummy_patient.toml for testing")


@pytest.fixture
def qml_style_numeric_data() -> Dict[str, Any]:
    """Mock QML-style data structure as it would come from the GUI."""
    return {
        "height": {"value": 180, "qt_type": "int"},
        "weight": {"value": 75.5, "qt_type": "double"},
        "blood_pressure": {
            "systolic": {"value": 120, "qt_type": "int"},
            "diastolic": {"value": 80, "qt_type": "int"},
            "qt_type": "BloodPressure",
        },
        "cholesterol": {
            "hdl": {"value": 1.2, "qt_type": "double"},
            "ldl": {"value": 3.4, "qt_type": "double"},
            "total": {"value": 4.6, "qt_type": "double"},
            "qt_type": "Cholesterol",
        },
    }


class TestQVariantDetection:
    """Test detection of QVariant objects in patient data."""

    def test_detect_qvariant_objects_in_dict(self) -> None:
        """Test that we can detect QVariant-like objects in nested dictionaries."""
        # Simulate what happens when QVariant objects get serialized
        qvariant_contaminated_data = {
            "height": {"value": 180, "qt_type": "int"},  # QML style
            "weight": 75.5,  # Normal value
            "blood_pressure": {
                "systolic": {"value": 120, "qt_type": "int"},
                "diastolic": 80,  # Mix of QML style and normal
                "qt_type": "BloodPressure",
            },
        }

        # Function to detect QVariant-like structures
        def contains_qvariant_structures(data: Any) -> bool:
            """Recursively check for QVariant-like objects."""
            if isinstance(data, dict):
                # Check if this looks like a QVariant object
                if "value" in data and "qt_type" in data:
                    return True
                # Check nested structures
                return any(contains_qvariant_structures(v) for v in data.values())
            elif isinstance(data, (list, tuple)):
                return any(contains_qvariant_structures(item) for item in data)
            return False

        assert contains_qvariant_structures(qvariant_contaminated_data), (
            "Should detect QVariant structures"
        )

        # Clean data should not trigger detection
        clean_data = {
            "height": 180,
            "weight": 75.5,
            "blood_pressure": {"systolic": 120, "diastolic": 80},
        }
        assert not contains_qvariant_structures(clean_data), (
            "Clean data should not trigger detection"
        )


class TestQMLDataConversion:
    """Test conversion from QML-style data to Python natives."""

    def test_dict_to_data_converts_numeric_fields(
        self, qml_style_numeric_data: Dict[str, Any]
    ) -> None:
        """Test that dict_to_data properly converts QML numeric fields."""
        # Test individual numeric conversions
        height_data = qml_style_numeric_data["height"]
        converted_height = dict_to_data(height_data)
        assert converted_height == 180
        assert isinstance(converted_height, int)

        weight_data = qml_style_numeric_data["weight"]
        converted_weight = dict_to_data(weight_data)
        assert converted_weight == pytest.approx(75.5)
        assert isinstance(converted_weight, float)

    def test_dict_to_data_converts_blood_pressure(self, qml_style_numeric_data):
        """Test conversion of BloodPressure with nested numeric fields."""
        bp_data = qml_style_numeric_data["blood_pressure"]
        converted_bp = dict_to_data(bp_data, expected_type=BloodPressure)

        assert isinstance(converted_bp, BloodPressure)
        assert converted_bp.systolic == 120
        assert converted_bp.diastolic == 80
        assert isinstance(converted_bp.systolic, int)
        assert isinstance(converted_bp.diastolic, int)

    def test_dict_to_data_converts_cholesterol(self, qml_style_numeric_data):
        """Test conversion of Cholesterol with nested float fields."""
        chol_data = qml_style_numeric_data["cholesterol"]
        converted_chol = dict_to_data(chol_data, expected_type=Cholesterol)

        assert isinstance(converted_chol, Cholesterol)
        assert converted_chol.hdl == 1.2
        assert converted_chol.ldl == 3.4
        assert converted_chol.total == 4.6
        assert isinstance(converted_chol.hdl, float)
        assert isinstance(converted_chol.ldl, float)
        assert isinstance(converted_chol.total, float)


class TestPatientDataModelIntegration:
    """Test PatientDataModel's handling of QML data."""

    def test_setfield_converts_qml_data_properly(self, sample_patient_with_numeric_fields):
        """Test that PatientDataModel.setField converts QML data to Python natives."""
        # Create PatientDataModel with real patient data
        model = PatientDataModel(sample_patient_with_numeric_fields)

        # Test setting height with QML-style data
        height_qml_data = {"value": 185, "qt_type": "int"}
        result = model.setField("height", height_qml_data)

        assert result["isValid"] is True
        assert model._patient.parameters.height == 185
        assert isinstance(model._patient.parameters.height, int), (
            "Height should be converted to native int"
        )

        # Test setting weight with QML-style data
        weight_qml_data = {"value": 82, "qt_type": "int"}
        result = model.setField("weight", weight_qml_data)

        assert result["isValid"] is True
        assert model._patient.parameters.weight == 82
        assert isinstance(model._patient.parameters.weight, int), (
            "Weight should be converted to native int (Weight is NewType based on int)"
        )


class TestSerializationRoundTrip:
    """Test complete save/load cycle to ensure no QVariant pollution."""

    def test_save_load_preserves_numeric_types(self, temp_dir, sample_patient_with_numeric_fields):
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

        # Check weight (int - Weight is a NewType based on int)
        assert isinstance(params.weight, int), f"Weight should be int, got {type(params.weight)}"
        assert params.weight == 75

        # Check BloodPressure fields
        assert isinstance(params.blood_pressure.systolic, int), (
            f"Systolic should be int, got {type(params.blood_pressure.systolic)}"
        )
        assert isinstance(params.blood_pressure.diastolic, int), (
            f"Diastolic should be int, got {type(params.blood_pressure.diastolic)}"
        )
        assert params.blood_pressure.systolic == 120
        assert params.blood_pressure.diastolic == 80

        # Check Cholesterol fields
        assert isinstance(params.cholesterol.hdl, float), (
            f"HDL should be float, got {type(params.cholesterol.hdl)}"
        )
        assert isinstance(params.cholesterol.ldl, float), (
            f"LDL should be float, got {type(params.cholesterol.ldl)}"
        )
        assert isinstance(params.cholesterol.total, float), (
            f"Total should be float, got {type(params.cholesterol.total)}"
        )
        assert params.cholesterol.hdl == 1.2
        assert params.cholesterol.ldl == 3.4
        assert params.cholesterol.total == 4.6

    def test_saved_toml_contains_no_qvariant_artifacts(
        self, temp_dir, sample_patient_with_numeric_fields
    ):
        """Test that the saved TOML file contains no QVariant-related artifacts."""
        save_path = temp_dir / "test_patient.zip"

        # Save the patient
        error = save_patient_data_advanced(sample_patient_with_numeric_fields, save_path)
        assert error is None, "Saving should succeed"

        # Extract and examine the patient.toml file
        with zipfile.ZipFile(save_path, "r") as zf:
            with zf.open("patient.toml") as f:
                toml_content = f.read().decode("utf-8")

        # Parse the TOML to check structure
        parsed_toml = tomlkit.parse(toml_content)

        # Verify no QVariant artifacts in the serialized data
        def check_no_qvariant_artifacts(data: Any, path: str = "") -> None:
            """Recursively check that there are no QVariant artifacts."""
            if isinstance(data, dict):
                # Check for QVariant-like structures
                if "value" in data and "qt_type" in data:
                    pytest.fail(f"Found QVariant artifact at {path}: {data}")

                # Check for suspicious type representations
                for key, value in data.items():
                    if isinstance(value, str) and "QVariant" in value:
                        pytest.fail(
                            f"Found QVariant string representation at {path}.{key}: {value}"
                        )
                    check_no_qvariant_artifacts(value, f"{path}.{key}")
            elif isinstance(data, (list, tuple)):
                for i, item in enumerate(data):
                    check_no_qvariant_artifacts(item, f"{path}[{i}]")

        check_no_qvariant_artifacts(parsed_toml)

        # Additionally, check that the raw TOML string doesn't contain QVariant references
        assert "QVariant" not in toml_content, "TOML content should not contain QVariant references"
        assert "qt_type" not in toml_content, "TOML content should not contain qt_type artifacts"


class TestQVariantSimulation:
    """Test simulation of the actual QVariant bug scenario."""

    def test_simulate_qvariant_contamination_bug(self, temp_dir):
        """Simulate the exact scenario where QVariants contaminate saved data."""
        # Create a patient with intentionally contaminated QVariant-like data
        # This simulates what happens when the GUI passes QVariant objects
        # that don't get properly converted

        # Step 1: Create patient with "contaminated" numeric fields
        contaminated_parameters = Parameters.__new__(Parameters)  # Bypass normal construction

        # Set fields that would come from QML as QVariant-like objects
        contaminated_parameters.dob = Dob(Date(2000, 1, 1))
        contaminated_parameters.sex = Sex.Male
        contaminated_parameters.region = Region.Northern_America

        # These are the problematic fields - they should be native types but might be QVariant objects
        # We'll simulate what happens if they somehow get through as dict objects
        contaminated_parameters.height = {"value": 180, "qt_type": "int"}  # This should be just 180
        contaminated_parameters.weight = {
            "value": 75.5,
            "qt_type": "double",
        }  # This should be just 75.5

        # Complex objects with nested contamination
        contaminated_parameters.blood_pressure = {
            "systolic": {"value": 120, "qt_type": "int"},
            "diastolic": {"value": 80, "qt_type": "int"},
            "qt_type": "BloodPressure",
        }

        contaminated_patient = Patient(
            name="Contaminated Patient", parameters=contaminated_parameters
        )

        # Step 2: Try to save - this should either fail or properly clean the data
        save_path = temp_dir / "contaminated_patient.zip"

        try:
            error = save_patient_data_advanced(contaminated_patient, save_path)

            if error is None:
                # If save succeeded, check that the data was cleaned during serialization
                with zipfile.ZipFile(save_path, "r") as zf:
                    with zf.open("patient.toml") as f:
                        toml_content = f.read().decode("utf-8")

                # The TOML should not contain any QVariant artifacts
                assert "qt_type" not in toml_content, (
                    "Saved data should not contain qt_type artifacts"
                )
                assert '"value"' not in toml_content.replace("value = ", ""), (
                    "Saved data should not contain nested value objects"
                )

                # Parse and verify the structure is clean
                parsed_toml = tomlkit.parse(toml_content)
                params = parsed_toml["parameters"]

                # Height and weight should be simple values, not nested objects
                assert isinstance(params.get("height"), (int, str)), (
                    f"Height should be simple value, got {type(params['height'])}"
                )
                assert isinstance(params.get("weight"), (float, str)), (
                    f"Weight should be simple value, got {type(params['weight'])}"
                )
            else:
                # If save failed, that's expected behavior for contaminated data
                pytest.skip(
                    "Save failed as expected with contaminated data - this indicates proper validation"
                )

        except Exception as e:
            # If an exception occurred, it might indicate the serialization is trying to handle QVariants
            if "QVariant" in str(e) or "qt_type" in str(e):
                pytest.fail(f"Serialization failed due to QVariant contamination: {e}")
            else:
                # Other exceptions might be expected (e.g., validation errors)
                raise


if __name__ == "__main__":
    pytest.main([__file__, "-v"])
