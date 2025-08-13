"""Tests for the conversion functions between QML and Python data types."""

from datetime import date
from enum import Enum

import pytest

from cadicalc.gui.convert import DictToData, dict_to_data
from cadicalc.patient import (
    BloodPressure,
    Cholesterol,
    Diuretics,
    EmbolicVascularOcclusion,
    HeartInsufficiency,
    Statins,
)
from cadicalc.util import Drug


class TestDictToData:
    """Test suite for the dict_to_data function and related functionality."""

    def test_primitive_values(self) -> None:
        """Test conversion of primitive values."""
        # Test integers
        assert dict_to_data(42) == 42
        assert dict_to_data(0) == 0
        assert dict_to_data(-1) == -1

        # Test floats (using pytest.approx for float comparison)
        assert dict_to_data(3.14) == pytest.approx(3.14)
        assert dict_to_data(0.0) == pytest.approx(0.0)
        assert dict_to_data(-2.5) == pytest.approx(-2.5)

        # Test strings
        assert dict_to_data("hello") == "hello"
        assert dict_to_data("") == ""

        # Test booleans
        assert dict_to_data(True) is True
        assert dict_to_data(False) is False

        # Test None
        assert dict_to_data(None) is None

    def test_value_types(self) -> None:
        """Test conversion of value types with qt_type."""
        # Integer values
        int_value = {"qt_type": "int", "value": 42}
        assert dict_to_data(int_value) == 42

        # Edge cases for integers
        assert dict_to_data({"qt_type": "int", "value": None}) == 0
        assert dict_to_data({"qt_type": "int", "value": ""}) == 0
        assert dict_to_data({"qt_type": "int", "value": "42"}) == 42  # String conversion

        # Float values
        float_value = {"qt_type": "double", "value": 3.14}
        assert dict_to_data(float_value) == pytest.approx(3.14)

        # Edge cases for floats
        assert dict_to_data({"qt_type": "double", "value": None}) == pytest.approx(0.0)
        assert dict_to_data({"qt_type": "double", "value": ""}) == pytest.approx(0.0)
        # String conversion to float
        assert dict_to_data({"qt_type": "double", "value": "3.14"}) == pytest.approx(3.14)

        # String values
        string_value = {"qt_type": "string", "value": "hello"}
        assert dict_to_data(string_value) == "hello"

        # Boolean values
        bool_value = {"qt_type": "bool", "value": True}
        assert dict_to_data(bool_value) is True

        # Missing value field
        assert dict_to_data({"qt_type": "int"}) is None

    def test_enum_values(self) -> None:
        """Test conversion of enum values."""

        # Define a test enum
        class TestEnum(Enum):
            FIRST = 1
            SECOND = 2
            THIRD = 3

        # Convert enum value
        enum_data = {"qt_type": "Enum", "value": 2}
        assert dict_to_data(enum_data, TestEnum) == TestEnum.SECOND

        # Invalid enum value
        invalid_enum = {"qt_type": "Enum", "value": 99}
        with pytest.raises(ValueError):
            dict_to_data(invalid_enum, TestEnum)

    def test_date_values(self) -> None:
        """Test conversion of date values."""
        # Valid date (legacy format)
        date_data = {"qt_type": "date", "value": "2025-06-30"}
        assert dict_to_data(date_data) == date(2025, 6, 30)

        # DatePickerToggle format
        date_picker_data = {"qt_type": "date", "year": 2023, "month": 12, "day": 15}
        assert dict_to_data(date_picker_data) == date(2023, 12, 15)

        # Invalid date format
        invalid_date = {"qt_type": "date", "value": "30-06-2025"}  # Wrong format
        assert dict_to_data(invalid_date) is None

        # Missing date
        assert dict_to_data({"qt_type": "date"}) is None

    def test_blood_pressure_conversion(self) -> None:
        """Test conversion of BloodPressure objects.

        This specifically tests the new structure with nested value objects
        as well as the old direct structure.
        """
        # Original flat structure
        bp_flat = {
            "qt_type": "BloodPressure",
            "dict": {
                "systolic": 120,
                "diastolic": 80,
            },
        }
        bp_result = dict_to_data(bp_flat)
        assert isinstance(bp_result, BloodPressure)
        assert bp_result.systolic == 120
        assert bp_result.diastolic == 80

        # New nested structure with value objects
        bp_nested = {
            "qt_type": "BloodPressure",
            "dict": {
                "systolic": {"qt_type": "int", "value": 130},
                "diastolic": {"qt_type": "int", "value": 85},
            },
        }
        bp_result2 = dict_to_data(bp_nested)
        assert isinstance(bp_result2, BloodPressure)
        assert bp_result2.systolic == 130
        assert bp_result2.diastolic == 85

        # Mixed structure (one nested, one flat)
        bp_mixed = {
            "qt_type": "BloodPressure",
            "dict": {"systolic": {"qt_type": "int", "value": 140}, "diastolic": 90},
        }
        bp_result3 = dict_to_data(bp_mixed)
        assert isinstance(bp_result3, BloodPressure)
        assert bp_result3.systolic == 140
        assert bp_result3.diastolic == 90

        # Edge case: missing values
        bp_missing = {"qt_type": "BloodPressure", "dict": {}}
        bp_result4 = dict_to_data(bp_missing)
        assert isinstance(bp_result4, BloodPressure)
        assert bp_result4.systolic == 0
        assert bp_result4.diastolic == 0

        # Edge case: invalid values (should be handled gracefully)
        bp_invalid = {
            "qt_type": "BloodPressure",
            "dict": {"systolic": "invalid", "diastolic": None},
        }
        bp_result5 = dict_to_data(bp_invalid)
        assert isinstance(bp_result5, BloodPressure)
        # Both should be converted to default values (0)
        assert bp_result5.systolic == 0
        assert bp_result5.diastolic == 0

    def test_cholesterol_conversion(self) -> None:
        """Test conversion of Cholesterol objects."""
        # Original flat structure
        chol_flat = {"qt_type": "Cholesterol", "dict": {"total": 200, "hdl": 60, "ldl": 120}}
        chol_result = dict_to_data(chol_flat)
        assert isinstance(chol_result, Cholesterol)
        assert chol_result.total == 200
        assert chol_result.hdl == 60
        assert chol_result.ldl == 120

        # New nested structure with value objects
        chol_nested = {
            "qt_type": "Cholesterol",
            "dict": {
                "total": {"qt_type": "int", "value": 190},
                "hdl": {"qt_type": "int", "value": 65},
                "ldl": {"qt_type": "int", "value": 110},
            },
        }
        chol_result2 = dict_to_data(chol_nested)
        assert isinstance(chol_result2, Cholesterol)
        assert chol_result2.total == 190
        assert chol_result2.hdl == 65
        assert chol_result2.ldl == 110

        # Edge case: string values that should be converted to integers
        chol_string = {
            "qt_type": "Cholesterol",
            "dict": {"total": "180", "hdl": "70", "ldl": "100"},
        }
        chol_result3 = dict_to_data(chol_string)
        assert isinstance(chol_result3, Cholesterol)
        assert chol_result3.total == 180
        assert chol_result3.hdl == 70
        assert chol_result3.ldl == 100

    def test_statins_conversion(self) -> None:
        """Test conversion of Statins objects."""
        # All false
        statins_all_false = {
            "qt_type": "Statins",
            "dict": {
                "fluvastatin": False,
                "pravastatin": False,
                "simvastatin": False,
                "atorvastatin": False,
                "lovastatin": False,
                "rosuvastatin": False,
            },
        }
        statins_result = dict_to_data(statins_all_false)
        assert isinstance(statins_result, Statins)
        assert not statins_result.fluvastatin
        assert not statins_result.pravastatin
        assert not statins_result.simvastatin
        assert not statins_result.atorvastatin
        assert not statins_result.lovastatin
        assert not statins_result.rosuvastatin

        # Some true
        statins_some_true = {
            "qt_type": "Statins",
            "dict": {
                "fluvastatin": True,
                "pravastatin": False,
                "simvastatin": True,
                "atorvastatin": False,
                "lovastatin": True,
                "rosuvastatin": False,
            },
        }
        statins_result2 = dict_to_data(statins_some_true)
        assert isinstance(statins_result2, Statins)
        assert statins_result2.fluvastatin
        assert not statins_result2.pravastatin
        assert statins_result2.simvastatin
        assert not statins_result2.atorvastatin
        assert statins_result2.lovastatin
        assert not statins_result2.rosuvastatin

        # Using integers instead of booleans (should convert to bool)
        statins_int = {
            "qt_type": "Statins",
            "dict": {
                "fluvastatin": 1,
                "pravastatin": 0,
                "simvastatin": 1,
                "atorvastatin": 0,
                "lovastatin": 1,
                "rosuvastatin": 0,
            },
        }
        statins_result3 = dict_to_data(statins_int)
        assert isinstance(statins_result3, Statins)
        assert statins_result3.fluvastatin
        assert not statins_result3.pravastatin
        assert statins_result3.simvastatin
        assert not statins_result3.atorvastatin
        assert statins_result3.lovastatin
        assert not statins_result3.rosuvastatin

    def test_drug_conversion(self) -> None:
        """Test conversion of Drug objects."""
        # Complete drug
        drug_complete = {
            "qt_type": "Drug",
            "name": {"qt_type": "string", "value": "Aspirin"},
            "dosage": {"qt_type": "string", "value": "100mg"},
            "producer": {"qt_type": "string", "value": "Bayer"},
        }
        drug_result = dict_to_data(drug_complete)
        assert isinstance(drug_result, Drug)
        assert drug_result.name == "Aspirin"
        assert drug_result.dosage == "100mg"
        assert drug_result.producer == "Bayer"

        # Partial drug (missing fields)
        drug_partial = {
            "qt_type": "Drug",
            "name": {"qt_type": "string", "value": "Ibuprofen"},
            "dosage": {"qt_type": "string", "value": "400mg"},
            # Missing producer
        }
        drug_result2 = dict_to_data(drug_partial)
        assert isinstance(drug_result2, Drug)
        assert drug_result2.name == "Ibuprofen"
        assert drug_result2.dosage == "400mg"
        assert drug_result2.producer is None

        # Empty drug
        drug_empty = {
            "qt_type": "Drug"
            # Missing all fields
        }
        drug_result3 = dict_to_data(drug_empty)
        assert isinstance(drug_result3, Drug)
        assert drug_result3.name is None
        assert drug_result3.dosage is None
        assert drug_result3.producer is None

    def test_diuretics_conversion(self) -> None:
        """Test conversion of Diuretics objects."""
        # Complete diuretics
        diuretics_data = {
            "qt_type": "Diuretics",
            "loop_diuretics": True,
            "torasemide": {
                "qt_type": "Drug",
                "name": {"qt_type": "string", "value": "Torasemide"},
                "dosage": {"qt_type": "string", "value": "10mg"},
                "producer": {"qt_type": "string", "value": "Pharma A"},
            },
            "furosemide": {
                "qt_type": "Drug",
                "name": {"qt_type": "string", "value": "Furosemide"},
                "dosage": {"qt_type": "string", "value": "40mg"},
                "producer": {"qt_type": "string", "value": "Pharma B"},
            },
            "thiazide_diuretics": {
                "qt_type": "Drug",
                "name": {"qt_type": "string", "value": "Hydrochlorothiazide"},
                "dosage": {"qt_type": "string", "value": "25mg"},
                "producer": {"qt_type": "string", "value": "Pharma C"},
            },
        }
        diuretics_result = dict_to_data(diuretics_data)
        assert isinstance(diuretics_result, Diuretics)
        assert diuretics_result.loop_diuretics
        assert isinstance(diuretics_result.torasemide, Drug)
        assert diuretics_result.torasemide.name == "Torasemide"
        assert isinstance(diuretics_result.furosemide, Drug)
        assert diuretics_result.furosemide.name == "Furosemide"
        assert isinstance(diuretics_result.thiazide_diuretics, Drug)
        assert diuretics_result.thiazide_diuretics.name == "Hydrochlorothiazide"

    def test_embolic_vascular_occlusion_conversion(self) -> None:
        """Test conversion of EmbolicVascularOcclusion objects."""
        # Complete data
        evo_data = {
            "qt_type": "EmbolicVascularOcclusion",
            "peripheral": True,
            "cerebro_vascular": False,
        }
        evo_result = dict_to_data(evo_data)
        assert isinstance(evo_result, EmbolicVascularOcclusion)
        assert evo_result.peripheral is True
        assert evo_result.cerebro_vascular is False

        # Using integers instead of booleans
        evo_int_data = {
            "qt_type": "EmbolicVascularOcclusion",
            "peripheral": 0,
            "cerebro_vascular": 1,
        }
        evo_int_result = dict_to_data(evo_int_data)
        assert isinstance(evo_int_result, EmbolicVascularOcclusion)
        assert evo_int_result.peripheral is False
        assert evo_int_result.cerebro_vascular is True

        # Missing fields
        evo_missing = {
            "qt_type": "EmbolicVascularOcclusion"
            # Missing fields should default to False
        }
        evo_missing_result = dict_to_data(evo_missing)
        assert isinstance(evo_missing_result, EmbolicVascularOcclusion)
        assert evo_missing_result.peripheral is False
        assert evo_missing_result.cerebro_vascular is False

    def test_heart_insufficiency_conversion(self) -> None:
        """Test conversion of HeartInsufficiency objects."""
        # Complete data with date as string
        hi_data = {
            "qt_type": "HeartInsufficiency",
            "first_diagnosis": "2020-01-15",
            "treatment_in_hospital": True,
            "nyha_stage": 2,  # Stage II
        }
        hi_result = dict_to_data(hi_data)
        assert isinstance(hi_result, HeartInsufficiency)
        assert hi_result.first_diagnosis == date(2020, 1, 15)
        assert hi_result.treatment_in_hospital is True
        assert hi_result.nyha_stage == HeartInsufficiency.NyhaStage.StageII

        # Missing fields (should use defaults)
        hi_missing = {
            "qt_type": "HeartInsufficiency",
            # Missing fields
        }
        hi_missing_result = dict_to_data(hi_missing)
        assert isinstance(hi_missing_result, HeartInsufficiency)
        # first_diagnosis should default to today's date
        assert hi_missing_result.first_diagnosis == date.today()
        assert hi_missing_result.treatment_in_hospital is None
        assert hi_missing_result.nyha_stage == HeartInsufficiency.NyhaStage.StageI

    def test_extract_int_value(self) -> None:
        """Test the _extract_int_value helper method."""
        # Direct integer
        assert DictToData._extract_int_value(42) == 42

        # Integer as string
        assert DictToData._extract_int_value("42") == 42

        # Nested object with value
        assert DictToData._extract_int_value({"value": 42}) == 42
        assert DictToData._extract_int_value({"value": "42"}) == 42

        # Edge cases
        assert DictToData._extract_int_value(None) == 0
        assert DictToData._extract_int_value({}) == 0
        assert DictToData._extract_int_value({"value": None}) == 0
        assert DictToData._extract_int_value({"value": ""}) == 0

        # Invalid values
        assert DictToData._extract_int_value("not_a_number") == 0
        assert DictToData._extract_int_value({"value": "not_a_number"}) == 0

        # Custom default
        assert DictToData._extract_int_value(None, default=999) == 999

    def test_extract_float_value(self) -> None:
        """Test the _extract_float_value helper method."""
        # Direct float
        assert DictToData._extract_float_value(3.14) == pytest.approx(3.14)

        # Float as string
        assert DictToData._extract_float_value("3.14") == pytest.approx(3.14)

        # Nested object with value
        assert DictToData._extract_float_value({"value": 3.14}) == pytest.approx(3.14)
        assert DictToData._extract_float_value({"value": "3.14"}) == pytest.approx(3.14)

        # Edge cases
        assert DictToData._extract_float_value(None) == pytest.approx(0.0)
        assert DictToData._extract_float_value({}) == pytest.approx(0.0)
        assert DictToData._extract_float_value({"value": None}) == pytest.approx(0.0)
        assert DictToData._extract_float_value({"value": ""}) == pytest.approx(0.0)

        # Invalid values
        assert DictToData._extract_float_value("not_a_number") == pytest.approx(0.0)
        assert DictToData._extract_float_value({"value": "not_a_number"}) == pytest.approx(0.0)

        # Custom default
        assert DictToData._extract_float_value(None, default=9.99) == pytest.approx(9.99)

    def test_real_world_scenario(self):
        """Test a real-world scenario combining multiple components."""
        # Create a complex nested structure similar to what might come from QML
        real_world_data = {
            "qt_type": "dict",
            "dict": {
                "blood_pressure": {
                    "qt_type": "BloodPressure",
                    "dict": {
                        "systolic": {"qt_type": "int", "value": 120},
                        "diastolic": {"qt_type": "int", "value": 80},
                    },
                },
                "cholesterol": {
                    "qt_type": "Cholesterol",
                    "dict": {
                        "total": {"qt_type": "int", "value": 200},
                        "hdl": {"qt_type": "int", "value": 60},
                        "ldl": {"qt_type": "int", "value": 120},
                    },
                },
                "medication": {
                    "statins": {
                        "qt_type": "Statins",
                        "dict": {
                            "atorvastatin": True,
                            "fluvastatin": False,
                            "lovastatin": False,
                            "pravastatin": False,
                            "rosuvastatin": False,
                            "simvastatin": False,
                        },
                    },
                    "diuretics": {
                        "qt_type": "Diuretics",
                        "loop_diuretics": True,
                        "torasemide": {
                            "qt_type": "Drug",
                            "name": {"qt_type": "string", "value": "Torasemide"},
                            "dosage": {"qt_type": "string", "value": "10mg"},
                            "producer": None,
                        },
                    },
                },
            },
        }

        # Process the data
        result = dict_to_data(real_world_data)

        # Verify the structure is correctly converted
        assert isinstance(result, dict)
        assert "blood_pressure" in result
        assert isinstance(result["blood_pressure"], BloodPressure)
        assert result["blood_pressure"].systolic == 120
        assert result["blood_pressure"].diastolic == 80

        assert "cholesterol" in result
        assert isinstance(result["cholesterol"], Cholesterol)
        assert result["cholesterol"].total == 200
        assert result["cholesterol"].hdl == 60
        assert result["cholesterol"].ldl == 120

        assert "medication" in result
        assert "statins" in result["medication"]
        assert isinstance(result["medication"]["statins"], Statins)
        assert result["medication"]["statins"].atorvastatin is True

        assert "diuretics" in result["medication"]
        assert isinstance(result["medication"]["diuretics"], Diuretics)
        assert result["medication"]["diuretics"].loop_diuretics is True
        assert isinstance(result["medication"]["diuretics"].torasemide, Drug)
        assert result["medication"]["diuretics"].torasemide.name == "Torasemide"
        assert result["medication"]["diuretics"].torasemide.dosage == "10mg"
