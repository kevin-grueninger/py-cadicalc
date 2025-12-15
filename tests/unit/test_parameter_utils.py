"""Tests for the parameter_utils module."""

import pytest

from cadicalc.gui.parameter_utils import (
    _get_fallback_parameter_info,
    _get_parameter_description,
    _get_single_parameter_info,
    get_parameter_info,
)


class TestGetParameterInfo:
    """Tests for get_parameter_info function."""

    def test_empty_keys_returns_empty_list(self):
        """Empty keys should return empty list."""
        result = get_parameter_info([])
        assert result == []

    def test_none_keys_returns_empty_list(self):
        """None keys should return empty list."""
        result = get_parameter_info(None)  # type: ignore
        assert result == []

    def test_with_clinical_data(self):
        """Should use clinical data bounds when provided."""
        clinical_data = {
            "age_years": {"min": 60.5, "max": 77.2, "average": 70.3},
        }
        result = get_parameter_info(["age_years"], clinical_data=clinical_data)

        assert len(result) == 1
        assert result[0]["param"] == "age_years"
        assert result[0]["actualLowerValue"] == 60.5
        assert result[0]["actualUpperValue"] == 77.2
        assert result[0]["actualCurrentValue"] == 70.3  # Uses average when no patient
        assert result[0]["isPlaceholder"] is True

    def test_normalized_value_calculation(self):
        """Should calculate normalized value correctly."""
        clinical_data = {
            "test_param": {"min": 0, "max": 100, "average": 50},
        }
        result = get_parameter_info(["test_param"], clinical_data=clinical_data)

        assert len(result) == 1
        # 50 is exactly in the middle of 0-100, so normalized value should be 0.5
        assert result[0]["currentValue"] == pytest.approx(0.5)

    def test_with_patient_value(self):
        """Should use patient value when patient is provided."""
        from cadicalc import file

        # Load a real patient from test data
        patient = file.import_patient_data("parameters.toml")
        assert patient is not None

        # Store original BMI and set a known value
        original_bmi = patient.parameters.bmi
        patient.parameters.bmi = 25.0

        clinical_data = {
            "bmi": {"min": 15, "max": 45, "average": 27},
        }

        try:
            result = get_parameter_info(["bmi"], patient=patient, clinical_data=clinical_data)

            assert len(result) == 1
            assert result[0]["actualCurrentValue"] == 25.0
            assert result[0]["isPlaceholder"] is False
            # 25 in range 15-45: (25-15)/(45-15) = 10/30 = 0.333...
            assert result[0]["currentValue"] == pytest.approx(0.333, rel=0.01)
        finally:
            # Restore original value
            patient.parameters.bmi = original_bmi

    def test_fallback_when_no_clinical_data(self):
        """Should use fallback bounds when clinical data not available."""
        result = get_parameter_info(["age"])

        assert len(result) == 1
        # Should use fallback bounds (18-100 for age)
        assert result[0]["actualLowerValue"] == 18
        assert result[0]["actualUpperValue"] == 100

    def test_multiple_keys(self):
        """Should return info for multiple keys."""
        clinical_data = {
            "age_years": {"min": 60, "max": 80, "average": 70},
            "bmi": {"min": 20, "max": 40, "average": 30},
        }
        result = get_parameter_info(["age_years", "bmi"], clinical_data=clinical_data)

        assert len(result) == 2
        assert result[0]["param"] == "age_years"
        assert result[1]["param"] == "bmi"


class TestGetFallbackParameterInfo:
    """Tests for _get_fallback_parameter_info function."""

    def test_age_fallback(self):
        """Age should have specific fallback values."""
        info = _get_fallback_parameter_info("age")
        assert info["lowerBound"] == 18
        assert info["upperBound"] == 100
        assert info["unit"] == "years"

    def test_bmi_fallback(self):
        """BMI should have specific fallback values."""
        info = _get_fallback_parameter_info("bmi")
        assert info["lowerBound"] == 15
        assert info["upperBound"] == 45
        assert info["unit"] == "kg/m²"

    def test_egfr_fallback(self):
        """eGFR should have specific fallback values."""
        info = _get_fallback_parameter_info("egfr_ml_min")
        assert info["lowerBound"] == 15
        assert info["upperBound"] == 120
        assert info["unit"] == "mL/min/1.73m²"

    def test_unknown_param_generic_fallback(self):
        """Unknown params should get generic fallback."""
        info = _get_fallback_parameter_info("unknown_parameter_xyz")
        assert info["lowerBound"] == 0
        assert info["upperBound"] == 100
        assert info["unit"] == ""


class TestGetParameterDescription:
    """Tests for _get_parameter_description function."""

    def test_known_param_description(self):
        """Known parameters should have descriptions."""
        desc = _get_parameter_description("age")
        assert "age" in desc.lower()

    def test_unknown_param_falls_back(self):
        """Unknown parameters should get a fallback description."""
        desc = _get_parameter_description("xyz_unknown")
        assert desc != ""  # Should have some description


class TestGetSingleParameterInfo:
    """Tests for _get_single_parameter_info function."""

    def test_with_dict_clinical_data(self):
        """Should handle dict structure in clinical data."""
        clinical_data = {"test": {"min": 10, "max": 50, "average": 30}}
        result = _get_single_parameter_info("test", None, clinical_data)

        assert result is not None
        assert result["actualLowerValue"] == 10
        assert result["actualUpperValue"] == 50
        assert result["actualMedianValue"] == 30

    def test_with_numeric_clinical_data(self):
        """Should handle simple numeric values in clinical data."""
        clinical_data = {"percentage": 45.5}
        result = _get_single_parameter_info("percentage", None, clinical_data)

        assert result is not None
        # Simple numeric uses fallback bounds but the value as median
        assert result["actualMedianValue"] == 45.5

    def test_is_within_bounds_true(self):
        """Should correctly set isWithinBounds when value is in range."""
        clinical_data = {"test": {"min": 0, "max": 100, "average": 50}}
        result = _get_single_parameter_info("test", None, clinical_data)

        assert result["isWithinBounds"] is True

    def test_normalized_value_clamped(self):
        """Normalized value should be clamped to [0, 1]."""
        from cadicalc import file

        # Load a real patient from test data
        patient = file.import_patient_data("parameters.toml")
        assert patient is not None

        # Store original BMI and set a value below min
        original_bmi = patient.parameters.bmi
        patient.parameters.bmi = 5.0  # Below the min of 15

        try:
            clinical_data = {"bmi": {"min": 15, "max": 45, "average": 30}}
            result = _get_single_parameter_info("bmi", patient, clinical_data)

            # Value 5 is below min 15, so normalized should be clamped to 0
            assert result["currentValue"] == 0
        finally:
            # Restore original value
            patient.parameters.bmi = original_bmi
