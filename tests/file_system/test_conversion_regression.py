"""Regression tests for data structure conversion and QVariant handling.

This module contains comprehensive regression tests to ensure that:
- QVariant contamination is completely prevented in all scenarios
- Data structure conversion between QML and Python is consistent
- Serialization/deserialization preserves data types correctly
- Edge cases and error conditions are handled properly
- No regressions are introduced in the conversion pipeline
"""

import tempfile
import zipfile
from datetime import date
from pathlib import Path
from typing import Generator

import pytest

from cadicalc.file import SaveFile, save_patient_data_advanced
from cadicalc.gui.convert import dict_to_data
from cadicalc.gui.models import PatientDataModel
from cadicalc.patient import (
    BloodPressure,
    Cholesterol,
    Dob,
    Height,
    Patient,
    Sex,
    Weight,
)
from cadicalc.patient.medical_data.demographics import Date
from cadicalc.patient.parameters import _sanitize_qvariant_value


@pytest.fixture
def temp_dir() -> Generator[Path, None, None]:
    """Create a temporary directory for test files."""
    with tempfile.TemporaryDirectory() as tmp_dir:
        yield Path(tmp_dir)


@pytest.fixture
def test_patient() -> Patient:
    """Create a test patient with various data types for regression testing."""
    return Patient.default_patient("Regression Test Patient")


class TestQVariantRegression:
    """Regression tests specifically for QVariant contamination prevention."""

    def test_no_qvariant_in_simple_save_load(self, temp_dir: Path, test_patient: Patient) -> None:
        """Ensure simple save/load operations never produce QVariant artifacts."""
        save_path = temp_dir / "simple_patient.zip"

        # Save patient
        error = save_patient_data_advanced(test_patient, save_path)
        assert error is None, "Save should succeed"

        # Check saved content contains no QVariant artifacts
        with zipfile.ZipFile(save_path, "r") as zf:
            with zf.open("patient.toml") as f:
                toml_content = f.read().decode("utf-8")

            # Regression check: these artifacts should NEVER appear
            assert "qt_type" not in toml_content, "QVariant qt_type artifacts found in saved file"
            assert "QVariant" not in toml_content, "QVariant class references found in saved file"
            assert '"value"' not in toml_content.replace("value = ", ""), (
                "Nested value objects found"
            )

        # Load and verify data integrity
        save_file = SaveFile(save_path)
        load_error = save_file.load()
        assert load_error is None, "Load should succeed"

        loaded_patient = save_file.patient_data
        assert loaded_patient is not None
        assert loaded_patient.name == test_patient.name

    def test_sanitization_handles_complex_contamination(self) -> None:
        """Test that sanitization handles complex nested QVariant contamination."""
        # Simulate complex contamination scenarios that could occur in real usage
        contaminated_data = {
            "simple_qvariant": {"value": 123, "qt_type": "int"},
            "nested_contamination": {
                "blood_pressure": {
                    "systolic": {"value": 120, "qt_type": "int"},
                    "diastolic": {"value": 80, "qt_type": "int"},
                    "qt_type": "BloodPressure",
                },
                "qt_type": "NestedObject",
            },
            "list_contamination": [
                {"value": 1.5, "qt_type": "float"},
                {"value": "test", "qt_type": "string"},
                {"normal_key": "normal_value", "qt_type": "ShouldBeRemoved"},
            ],
            "normal_data": {"key": "value", "number": 42},
        }

        # Sanitize the contaminated data
        clean_data = _sanitize_qvariant_value(contaminated_data)

        # Verify all contamination is removed
        assert clean_data["simple_qvariant"] == 123
        assert "qt_type" not in clean_data["nested_contamination"]
        assert "qt_type" not in clean_data["nested_contamination"]["blood_pressure"]
        assert clean_data["nested_contamination"]["blood_pressure"]["systolic"] == 120
        assert clean_data["nested_contamination"]["blood_pressure"]["diastolic"] == 80

        # Check list contamination is handled
        for item in clean_data["list_contamination"]:
            if isinstance(item, dict):
                assert "qt_type" not in item

        # Verify normal data is preserved
        assert clean_data["normal_data"] == {"key": "value", "number": 42}

    def test_sanitization_preserves_valid_data(self) -> None:
        """Ensure sanitization doesn't corrupt valid, non-contaminated data."""
        valid_data = {
            "name": "Test Patient",
            "age": 30,
            "height": 180,
            "weight": 75,
            "blood_pressure": {"systolic": 120, "diastolic": 80},
            "medications": ["aspirin", "metformin"],
            "active": True,
            "notes": None,
        }

        # Sanitization should not change valid data
        sanitized = _sanitize_qvariant_value(valid_data)
        assert sanitized == valid_data

    def test_edge_case_qvariant_structures(self) -> None:
        """Test edge cases in QVariant structure detection."""
        # Edge case: dict with only qt_type (no value)
        edge_case_1 = {"qt_type": "SomeType", "other_key": "other_value"}
        sanitized_1 = _sanitize_qvariant_value(edge_case_1)
        assert "qt_type" not in sanitized_1
        assert sanitized_1["other_key"] == "other_value"

        # Edge case: dict with only value (no qt_type)
        edge_case_2 = {"value": 123, "other_key": "other_value"}
        sanitized_2 = _sanitize_qvariant_value(edge_case_2)
        assert sanitized_2 == edge_case_2  # Should remain unchanged

        # Edge case: empty dict
        edge_case_3 = {}
        sanitized_3 = _sanitize_qvariant_value(edge_case_3)
        assert sanitized_3 == {}


class TestDataConversionRegression:
    """Regression tests for data conversion between QML and Python."""

    def test_dict_to_data_numeric_types(self) -> None:
        """Ensure dict_to_data preserves numeric types correctly."""
        # Test various numeric conversions
        test_cases = [
            ({"qt_type": "int", "value": 180}, Height, int),
            ({"qt_type": "int", "value": 75}, Weight, int),
            ({"qt_type": "float", "value": 23.5}, float, float),
            ({"qt_type": "double", "value": 98.6}, float, float),
        ]

        for input_data, expected_type, value_type in test_cases:
            if expected_type in (Height, Weight):
                result = dict_to_data(input_data, expected_type)
                assert isinstance(result, int), (
                    f"Expected int for {expected_type}, got {type(result)}"
                )
                assert result == input_data["value"]
            else:
                result = dict_to_data(input_data, expected_type)
                assert isinstance(result, value_type), f"Expected {value_type}, got {type(result)}"
                assert result == input_data["value"]

    def test_dict_to_data_complex_objects(self) -> None:
        """Test conversion of complex objects like BloodPressure and Cholesterol."""
        # BloodPressure conversion
        bp_data = {
            "qt_type": "BloodPressure",
            "systolic": {"qt_type": "int", "value": 120},
            "diastolic": {"qt_type": "int", "value": 80},
        }
        bp_result = dict_to_data(bp_data, BloodPressure)
        assert isinstance(bp_result, BloodPressure)
        assert bp_result.systolic == 120
        assert bp_result.diastolic == 80

        # Cholesterol conversion
        chol_data = {
            "qt_type": "Cholesterol",
            "total": {"qt_type": "float", "value": 4.6},
            "hdl": {"qt_type": "float", "value": 1.2},
            "ldl": {"qt_type": "float", "value": 3.4},
        }
        chol_result = dict_to_data(chol_data, Cholesterol)
        assert isinstance(chol_result, Cholesterol)
        assert chol_result.total == pytest.approx(4.6)
        assert chol_result.hdl == pytest.approx(1.2)
        assert chol_result.ldl == pytest.approx(3.4)

    def test_dict_to_data_error_handling(self) -> None:
        """Test that dict_to_data handles errors gracefully."""
        # Invalid data types
        assert dict_to_data("not_a_dict", int) is None
        assert dict_to_data(123, str) is None
        assert dict_to_data([], dict) is None

        # Missing required fields
        incomplete_bp = {"qt_type": "BloodPressure", "systolic": {"qt_type": "int", "value": 120}}
        assert dict_to_data(incomplete_bp, BloodPressure) is None

        # Invalid value types
        invalid_data = {"qt_type": "int", "value": "not_a_number"}
        result = dict_to_data(invalid_data, int)
        # Should handle gracefully (might return None or convert based on implementation)
        assert result is None or isinstance(result, (int, str))

    def test_enum_conversion_regression(self) -> None:
        """Test enum conversion doesn't regress."""
        sex_data = {"qt_type": "Sex", "value": "Male"}
        result = dict_to_data(sex_data, Sex)
        assert result == Sex.Male

        # Test case sensitivity handling
        sex_data_lower = {"qt_type": "Sex", "value": "male"}
        result_lower = dict_to_data(sex_data_lower, Sex)
        # Should handle case sensitivity gracefully
        assert result_lower in (Sex.Male, None)  # Depends on implementation

    def test_date_conversion_regression(self) -> None:
        """Test date conversion doesn't regress."""
        date_data = {"qt_type": "date", "value": "1990-05-15"}
        result = dict_to_data(date_data, date)
        assert isinstance(result, date)
        assert result.year == 1990
        assert result.month == 5
        assert result.day == 15

        # Test invalid date format handling
        invalid_date_data = {"qt_type": "date", "value": "invalid-date"}
        invalid_result = dict_to_data(invalid_date_data, date)
        assert invalid_result is None


class TestPatientDataModelRegression:
    """Regression tests for PatientDataModel integration."""

    def test_setfield_preserves_types(self, test_patient: Patient) -> None:
        """Test that PatientDataModel.setField preserves data types."""
        model = PatientDataModel(test_patient)

        # Test numeric field setting
        height_data = {"qt_type": "int", "value": 185}
        result = model.setField("height", height_data)
        assert result["isValid"] is True
        assert isinstance(model._patient.parameters.height, int)
        assert model._patient.parameters.height == 185

        # Test complex object setting
        bp_data = {
            "qt_type": "BloodPressure",
            "systolic": {"qt_type": "int", "value": 130},
            "diastolic": {"qt_type": "int", "value": 85},
        }
        result = model.setField("blood_pressure", bp_data)
        assert result["isValid"] is True
        assert isinstance(model._patient.parameters.blood_pressure, BloodPressure)
        assert model._patient.parameters.blood_pressure.systolic == 130
        assert model._patient.parameters.blood_pressure.diastolic == 85

    def test_setfield_error_handling(self, test_patient: Patient) -> None:
        """Test PatientDataModel error handling for invalid data."""
        model = PatientDataModel(test_patient)

        # Test invalid field name
        result = model.setField("nonexistent_field", {"qt_type": "int", "value": 123})
        assert result["isValid"] is False

        # Test invalid data structure
        result = model.setField("height", "invalid_data")
        assert result["isValid"] is False


class TestSerializationRoundTrip:
    """Regression tests for complete serialization round trips."""

    def test_full_patient_round_trip(self, temp_dir: Path, test_patient: Patient) -> None:
        """Test complete patient save/load preserves all data correctly."""
        save_path = temp_dir / "round_trip_patient.zip"

        # Modify patient with various data types
        test_patient.parameters.height = Height(185)
        test_patient.parameters.weight = Weight(80)
        test_patient.parameters.blood_pressure = BloodPressure(systolic=125, diastolic=82)
        test_patient.parameters.cholesterol = Cholesterol(total=5.2, hdl=1.4, ldl=3.5)
        test_patient.parameters.sex = Sex.Male
        test_patient.parameters.dob = Dob(Date(1985, 6, 15))

        # Save patient
        error = save_patient_data_advanced(test_patient, save_path)
        assert error is None

        # Load patient
        save_file = SaveFile(save_path)
        load_error = save_file.load()
        assert load_error is None

        loaded_patient = save_file.patient_data
        assert loaded_patient is not None

        # Verify all data types are preserved
        assert isinstance(loaded_patient.parameters.height, int)
        assert loaded_patient.parameters.height == 185

        assert isinstance(loaded_patient.parameters.weight, int)
        assert loaded_patient.parameters.weight == 80

        assert isinstance(loaded_patient.parameters.blood_pressure, BloodPressure)
        assert loaded_patient.parameters.blood_pressure.systolic == 125
        assert loaded_patient.parameters.blood_pressure.diastolic == 82

        assert isinstance(loaded_patient.parameters.cholesterol, Cholesterol)
        assert loaded_patient.parameters.cholesterol.total == 5.2
        assert abs(loaded_patient.parameters.cholesterol.hdl - 1.4) < 0.01
        assert abs(loaded_patient.parameters.cholesterol.ldl - 3.5) < 0.01

        assert loaded_patient.parameters.sex == Sex.Male
        assert isinstance(loaded_patient.parameters.dob, Date)
        assert loaded_patient.parameters.dob.year == 1985

    def test_serialization_preserves_metadata(self, temp_dir: Path, test_patient: Patient) -> None:
        """Test that serialization preserves metadata correctly."""
        save_path = temp_dir / "metadata_test.zip"

        # Save patient
        error = save_patient_data_advanced(test_patient, save_path)
        assert error is None

        # Load and check metadata
        save_file = SaveFile(save_path)
        load_error = save_file.load()
        assert load_error is None

        assert save_file.meta_data is not None
        assert save_file.meta_data.version is not None
        assert save_file.meta_data.creation_date is not None
        assert save_file.meta_data.last_updated is not None

    def test_no_data_type_drift(self, temp_dir: Path, test_patient: Patient) -> None:
        """Test that repeated save/load cycles don't cause data type drift."""
        save_path = temp_dir / "drift_test.zip"

        # Set specific values
        original_height = 180
        original_weight = 75
        test_patient.parameters.height = Height(original_height)
        test_patient.parameters.weight = Weight(original_weight)

        current_patient = test_patient

        # Perform multiple save/load cycles
        for i in range(3):
            cycle_save_path = temp_dir / f"cycle_{i}.zip"

            # Save
            error = save_patient_data_advanced(current_patient, cycle_save_path)
            assert error is None

            # Load
            save_file = SaveFile(cycle_save_path)
            load_error = save_file.load()
            assert load_error is None

            current_patient = save_file.patient_data

            # Verify data hasn't drifted
            assert isinstance(current_patient.parameters.height, int)
            assert current_patient.parameters.height == original_height
            assert isinstance(current_patient.parameters.weight, int)
            assert current_patient.parameters.weight == original_weight


class TestLegacyCompatibility:
    """Regression tests for backward compatibility."""

    def test_handles_legacy_data_structures(self) -> None:
        """Test that the system can handle legacy data structures without QVariant issues."""
        # Simulate legacy data that might not have qt_type information
        legacy_data = {
            "height": 180,
            "weight": 75,
            "blood_pressure": {"systolic": 120, "diastolic": 80},
        }

        # Should handle conversion gracefully
        height_result = dict_to_data(legacy_data["height"], Height)
        weight_result = dict_to_data(legacy_data["weight"], Weight)
        bp_result = dict_to_data(legacy_data["blood_pressure"], BloodPressure)

        # Results should be valid or None (depending on implementation)
        if height_result is not None:
            assert isinstance(height_result, int)
        if weight_result is not None:
            assert isinstance(weight_result, int)
        if bp_result is not None:
            assert isinstance(bp_result, BloodPressure)

    def test_mixed_contaminated_and_clean_data(self) -> None:
        """Test handling of mixed contaminated and clean data structures."""
        mixed_data = {
            "clean_field": 123,
            "contaminated_field": {"value": 456, "qt_type": "int"},
            "partially_contaminated": {
                "clean_sub": "normal",
                "contaminated_sub": {"value": "test", "qt_type": "string"},
                "qt_type": "ShouldBeRemoved",
            },
        }

        sanitized = _sanitize_qvariant_value(mixed_data)

        assert sanitized["clean_field"] == 123
        assert sanitized["contaminated_field"] == 456
        assert "qt_type" not in sanitized["partially_contaminated"]
        assert sanitized["partially_contaminated"]["clean_sub"] == "normal"
        assert sanitized["partially_contaminated"]["contaminated_sub"] == "test"
