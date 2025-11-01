"""Property-based tests for the conversion functions between QML and Python data types."""

from datetime import date
from enum import Enum

import pytest
from hypothesis import given
from hypothesis import strategies as st
from hypothesis.strategies import composite

from cadicalc.gui.convert import DictToData, dict_to_data
from cadicalc.patient import (
    BloodPressure,
    Cholesterol,
    Statins,
)
from cadicalc.util import Drug


# Define a sample enum for testing
class SampleEnum(Enum):
    """Sample enum for testing."""

    FIRST = 1
    SECOND = 2
    THIRD = 3


# Custom strategies
@composite
def qml_primitive_values(draw):
    """Generate primitive values that could come from QML."""
    return draw(
        st.one_of(
            st.integers(),
            st.floats(allow_nan=False, allow_infinity=False),
            st.text(),
            st.booleans(),
            st.none(),
        )
    )


@composite
def qml_value_objects(draw):
    """Generate QML value objects with different qt_types."""
    qt_type = draw(
        st.sampled_from(["int", "double", "string", "str", "bool", "Boolean", "date", "Enum"])
    )

    # Generate value based on qt_type
    if qt_type == "int":
        value = draw(
            st.one_of(
                st.integers(),
                st.text(alphabet="0123456789").map(lambda x: int(x) if x else None),
                st.none(),
            )
        )
    elif qt_type == "double":
        value = draw(
            st.one_of(
                st.floats(allow_nan=False, allow_infinity=False),
                # Generate valid float strings with at most one decimal point
                st.text(alphabet="0123456789").map(lambda x: float(x) if x else None),
                st.builds(
                    lambda i, f: f"{i}.{f}",
                    st.text(alphabet="0123456789", min_size=0),
                    st.text(alphabet="0123456789", min_size=1),
                ).map(lambda x: float(x)),
                st.none(),
            )
        )
    elif qt_type in ("string", "str"):
        value = draw(st.one_of(st.text(), st.none()))
    elif qt_type in ("bool", "Boolean"):
        value = draw(st.one_of(st.booleans(), st.integers().map(bool), st.none()))
    elif qt_type == "date":
        # Generate valid ISO date strings and some invalid ones
        value = draw(
            st.one_of(
                st.dates().map(lambda d: d.isoformat()),
                st.text(min_size=1),
                st.none(),
            )
        )
    elif qt_type == "Enum":
        value = draw(
            st.one_of(
                st.integers(min_value=1, max_value=3),
                st.integers(min_value=10, max_value=20),  # Invalid values
                st.none(),
            )
        )

    # Sometimes include a value field, sometimes don't
    if draw(st.booleans()):
        return {"qt_type": qt_type, "value": value}
    else:
        return {"qt_type": qt_type}


@composite
def qml_blood_pressure_data(draw):
    """Generate QML BloodPressure data objects with both old and new structures."""
    # Decide on structure type: flat, nested, mixed, or missing fields
    structure_type = draw(st.sampled_from(["flat", "nested", "mixed", "missing"]))

    if structure_type == "flat":
        systolic = draw(st.integers(min_value=-100, max_value=300))
        diastolic = draw(st.integers(min_value=-100, max_value=300))
        return {
            "qt_type": "BloodPressure",
            "dict": {
                "systolic": systolic,
                "diastolic": diastolic,
            },
        }
    elif structure_type == "nested":
        systolic_value = draw(st.integers(min_value=-100, max_value=300))
        diastolic_value = draw(st.integers(min_value=-100, max_value=300))
        return {
            "qt_type": "BloodPressure",
            "dict": {
                "systolic": {"qt_type": "int", "value": systolic_value},
                "diastolic": {"qt_type": "int", "value": diastolic_value},
            },
        }
    elif structure_type == "mixed":
        # One field nested, one flat
        systolic_nested = draw(st.booleans())
        systolic = draw(st.integers(min_value=-100, max_value=300))
        diastolic = draw(st.integers(min_value=-100, max_value=300))

        dict_data = {"qt_type": "BloodPressure", "dict": {}}

        if systolic_nested:
            dict_data["dict"]["systolic"] = {"qt_type": "int", "value": systolic}
            dict_data["dict"]["diastolic"] = diastolic
        else:
            dict_data["dict"]["systolic"] = systolic
            dict_data["dict"]["diastolic"] = {"qt_type": "int", "value": diastolic}

        return dict_data
    else:  # missing
        include_systolic = draw(st.booleans())
        include_diastolic = draw(st.booleans())

        dict_data = {"qt_type": "BloodPressure", "dict": {}}

        if include_systolic:
            if draw(st.booleans()):
                dict_data["dict"]["systolic"] = draw(st.integers(min_value=-100, max_value=300))
            else:
                dict_data["dict"]["systolic"] = {
                    "qt_type": "int",
                    "value": draw(st.integers(min_value=-100, max_value=300)),
                }

        if include_diastolic:
            if draw(st.booleans()):
                dict_data["dict"]["diastolic"] = draw(st.integers(min_value=-100, max_value=300))
            else:
                dict_data["dict"]["diastolic"] = {
                    "qt_type": "int",
                    "value": draw(st.integers(min_value=-100, max_value=300)),
                }

        return dict_data


@composite
def qml_cholesterol_data(draw):
    """Generate QML Cholesterol data objects with both old and new structures."""
    # Decide on structure type: flat, nested, mixed, or missing fields
    structure_type = draw(st.sampled_from(["flat", "nested", "mixed", "missing"]))

    if structure_type == "flat":
        total = draw(st.integers(min_value=0, max_value=500))
        hdl = draw(st.integers(min_value=0, max_value=150))
        ldl = draw(st.integers(min_value=0, max_value=300))
        return {
            "qt_type": "Cholesterol",
            "dict": {
                "total": total,
                "hdl": hdl,
                "ldl": ldl,
            },
        }
    elif structure_type == "nested":
        total_value = draw(st.integers(min_value=0, max_value=500))
        hdl_value = draw(st.integers(min_value=0, max_value=150))
        ldl_value = draw(st.integers(min_value=0, max_value=300))
        return {
            "qt_type": "Cholesterol",
            "dict": {
                "total": {"qt_type": "int", "value": total_value},
                "hdl": {"qt_type": "int", "value": hdl_value},
                "ldl": {"qt_type": "int", "value": ldl_value},
            },
        }
    elif structure_type == "mixed":
        # Mix of nested and flat values
        dict_data = {"qt_type": "Cholesterol", "dict": {}}

        # Randomly choose which fields use nested structure
        for field, max_val in [("total", 500), ("hdl", 150), ("ldl", 300)]:
            value = draw(st.integers(min_value=0, max_value=max_val))
            if draw(st.booleans()):
                dict_data["dict"][field] = {"qt_type": "int", "value": value}
            else:
                dict_data["dict"][field] = value

        return dict_data
    else:  # missing
        dict_data = {"qt_type": "Cholesterol", "dict": {}}

        # Randomly include/exclude fields
        for field, max_val in [("total", 500), ("hdl", 150), ("ldl", 300)]:
            if draw(st.booleans()):
                value = draw(st.integers(min_value=0, max_value=max_val))
                if draw(st.booleans()):
                    dict_data["dict"][field] = {"qt_type": "int", "value": value}
                else:
                    dict_data["dict"][field] = value

        return dict_data


@composite
def qml_statins_data(draw):
    """Generate QML Statins data objects."""
    dict_data = {"qt_type": "Statins", "dict": {}}

    # Randomly set each statin field
    for field in [
        "fluvastatin",
        "pravastatin",
        "simvastatin",
        "atorvastatin",
        "lovastatin",
        "rosuvastatin",
    ]:
        # Include the field?
        if draw(st.booleans()):
            # Use boolean or int representation
            use_int = draw(st.booleans())
            is_active = draw(st.booleans())

            if use_int:
                dict_data["dict"][field] = 1 if is_active else 0
            else:
                dict_data["dict"][field] = is_active

    return dict_data


@composite
def qml_drug_data(draw):
    """Generate QML Drug data objects."""
    # Decide how complete the drug data should be
    completeness = draw(st.sampled_from(["complete", "partial", "empty"]))

    dict_data = {"qt_type": "Drug"}

    if completeness == "empty":
        return dict_data

    # For non-empty cases, randomly include/exclude fields
    if completeness == "complete" or draw(st.booleans()):
        dict_data["name"] = {"qt_type": "string", "value": draw(st.text(min_size=1))}

    if completeness == "complete" or draw(st.booleans()):
        dict_data["dosage"] = {"qt_type": "string", "value": draw(st.text(min_size=1))}

    if completeness == "complete" or draw(st.booleans()):
        # Sometimes include producer, sometimes set to None
        if draw(st.booleans()):
            dict_data["producer"] = {"qt_type": "string", "value": draw(st.text(min_size=1))}
        else:
            dict_data["producer"] = None

    return dict_data


class TestPropertyBasedDictToData:
    """Property-based tests for the dict_to_data function."""

    @given(qml_primitive_values())
    def test_primitive_values(self, value):
        """Test that primitive values pass through the conversion unchanged."""
        result = dict_to_data(value)
        assert result == value

    @given(qml_value_objects())
    def test_value_objects(self, value_obj):
        """Test conversion of value objects with different qt_types."""
        qt_type = value_obj.get("qt_type")

        # Skip Enum tests that need an expected_type parameter
        if qt_type == "Enum":
            return

        result = dict_to_data(value_obj)

        # For value objects without a "value" field, we expect None
        if "value" not in value_obj:
            assert result is None
            return

        # Check specific type conversions
        if qt_type == "int":
            if value_obj["value"] is None or value_obj["value"] == "":
                assert result == 0
            else:
                try:
                    expected = int(value_obj["value"])
                    assert result == expected
                except (ValueError, TypeError):
                    assert result == 0

        elif qt_type == "double":
            if value_obj["value"] is None or value_obj["value"] == "":
                assert result == 0.0
            else:
                try:
                    expected = float(value_obj["value"])
                    assert result == pytest.approx(expected)
                except (ValueError, TypeError):
                    assert result == 0.0

        elif qt_type in ("string", "str"):
            if value_obj["value"] is None:
                assert result == ""
            else:
                assert result == str(value_obj["value"])

        elif qt_type in ("bool", "Boolean"):
            if value_obj["value"] is None:
                assert result is None
            else:
                assert result is bool(value_obj["value"])

        elif qt_type == "date":
            if value_obj["value"] is None:
                assert result is None
            else:
                try:
                    # Try to parse the date
                    year, month, day = map(int, value_obj["value"].split("-"))
                    expected = date(year, month, day)
                    assert result == expected
                except Exception:
                    # Invalid date format should return None
                    assert result is None

    @given(st.sampled_from([1, 2, 3, 99]))
    def test_enum_conversion(self, enum_value):
        """Test conversion of enum values."""
        enum_data = {"qt_type": "Enum", "value": enum_value}

        # Valid values should convert successfully
        if enum_value in [1, 2, 3]:
            result = dict_to_data(enum_data, SampleEnum)
            assert result == SampleEnum(enum_value)
        else:
            # Invalid values should raise ValueError
            with pytest.raises(ValueError):
                dict_to_data(enum_data, SampleEnum)

    @given(qml_blood_pressure_data())
    def test_blood_pressure_conversion(self, bp_data):
        """Test conversion of BloodPressure objects with various structures."""
        result = dict_to_data(bp_data)

        # The result should always be a BloodPressure object
        assert isinstance(result, BloodPressure)

        # Extract expected values from the test data
        dict_data = bp_data.get("dict", {})

        # Check systolic
        systolic = dict_data.get("systolic", 0)
        if isinstance(systolic, dict) and "value" in systolic:
            expected_systolic = int(systolic["value"]) if systolic["value"] not in (None, "") else 0
            try:
                expected_systolic = int(expected_systolic)
            except (ValueError, TypeError):
                expected_systolic = 0
        else:
            try:
                expected_systolic = int(systolic) if systolic not in (None, "") else 0
            except (ValueError, TypeError):
                expected_systolic = 0

        assert result.systolic == expected_systolic

        # Check diastolic
        diastolic = dict_data.get("diastolic", 0)
        if isinstance(diastolic, dict) and "value" in diastolic:
            expected_diastolic = (
                int(diastolic["value"]) if diastolic["value"] not in (None, "") else 0
            )
            try:
                expected_diastolic = int(expected_diastolic)
            except (ValueError, TypeError):
                expected_diastolic = 0
        else:
            try:
                expected_diastolic = int(diastolic) if diastolic not in (None, "") else 0
            except (ValueError, TypeError):
                expected_diastolic = 0

        assert result.diastolic == expected_diastolic

    @given(qml_cholesterol_data())
    def test_cholesterol_conversion(self, chol_data):
        """Test conversion of Cholesterol objects with various structures."""
        result = dict_to_data(chol_data)

        # The result should always be a Cholesterol object
        assert isinstance(result, Cholesterol)

        # Extract expected values from the test data
        dict_data = chol_data.get("dict", {})

        # Helper function to extract int values from direct or nested data
        def extract_expected_int(data, default=0):
            if isinstance(data, dict) and "value" in data:
                try:
                    return int(data["value"]) if data["value"] not in (None, "") else default
                except (ValueError, TypeError):
                    return default
            else:
                try:
                    return int(data) if data not in (None, "") else default
                except (ValueError, TypeError):
                    return default

        # Check total
        total = dict_data.get("total", 0)
        expected_total = extract_expected_int(total)
        assert result.total == expected_total

        # Check HDL
        hdl = dict_data.get("hdl", 0)
        expected_hdl = extract_expected_int(hdl)
        assert result.hdl == expected_hdl

        # Check LDL
        ldl = dict_data.get("ldl", 0)
        expected_ldl = extract_expected_int(ldl)
        assert result.ldl == expected_ldl

    @given(qml_statins_data())
    def test_statins_conversion(self, statins_data):
        """Test conversion of Statins objects."""
        result = dict_to_data(statins_data)

        # The result should always be a Statins object
        assert isinstance(result, Statins)

        # Extract expected values from the test data
        dict_data = statins_data.get("dict", {})

        # Check each statin field
        for field in [
            "fluvastatin",
            "pravastatin",
            "simvastatin",
            "atorvastatin",
            "lovastatin",
            "rosuvastatin",
        ]:
            value = dict_data.get(field, False)
            expected = bool(value)  # Convert to bool (handles 0/1 and True/False)
            assert getattr(result, field) is expected

    @given(qml_drug_data())
    def test_drug_conversion(self, drug_data):
        """Test conversion of Drug objects."""
        result = dict_to_data(drug_data)

        # The result should always be a Drug object
        assert isinstance(result, Drug)

        # Extract and check name
        name_data = drug_data.get("name")
        if name_data is not None and isinstance(name_data, dict) and "value" in name_data:
            expected_name = str(name_data["value"]) if name_data["value"] is not None else None
        else:
            expected_name = None
        assert result.name == expected_name

        # Extract and check dosage
        dosage_data = drug_data.get("dosage")
        if dosage_data is not None and isinstance(dosage_data, dict) and "value" in dosage_data:
            expected_dosage = (
                str(dosage_data["value"]) if dosage_data["value"] is not None else None
            )
        else:
            expected_dosage = None
        assert result.dosage == expected_dosage

        # Extract and check producer
        producer_data = drug_data.get("producer")
        if producer_data is None:
            expected_producer = None
        elif isinstance(producer_data, dict) and "value" in producer_data:
            expected_producer = (
                str(producer_data["value"]) if producer_data["value"] is not None else None
            )
        else:
            expected_producer = None
        assert result.producer == expected_producer

    def _test_primitive_extraction(self, data):
        """Helper method to test primitive extraction for the extract helpers."""
        # Test int extraction
        int_result = DictToData._extract_int_value(data)
        if data is None or data == "":
            assert int_result == 0
        # Special case for boolean values
        elif isinstance(data, bool):
            assert int_result == 0
        else:
            try:
                expected_int = int(data)
                assert int_result == expected_int
            except (ValueError, TypeError):
                assert int_result == 0

        # Test float extraction
        float_result = DictToData._extract_float_value(data)
        if data is None or data == "":
            assert float_result == pytest.approx(0.0)
        # Special case for boolean values
        elif isinstance(data, bool):
            assert float_result == pytest.approx(0.0)
        else:
            try:
                expected_float = float(data)
                assert float_result == pytest.approx(expected_float)
            except (ValueError, TypeError):
                assert float_result == pytest.approx(0.0)

    def _test_primitive_with_default(self, data):
        """Helper method to test primitive extraction with custom defaults."""
        # Boolean values are a special case - they convert to 0/0.0 as per implementation
        if isinstance(data, bool):
            assert DictToData._extract_int_value(data, default=999) == 0
            assert DictToData._extract_float_value(data, default=99.9) == pytest.approx(0.0)
            return

        custom_int_result = DictToData._extract_int_value(data, default=999)
        custom_float_result = DictToData._extract_float_value(data, default=99.9)

        if data is None or data == "":
            assert custom_int_result == 999
            assert custom_float_result == pytest.approx(99.9)
            return

        try:
            expected_int = int(data)
            assert custom_int_result == expected_int
        except (ValueError, TypeError):
            assert custom_int_result == 999

        try:
            expected_float = float(data)
            assert custom_float_result == pytest.approx(expected_float)
        except (ValueError, TypeError):
            assert custom_float_result == pytest.approx(99.9)

    def _test_dict_extraction(self, data):
        """Helper method to test dictionary extraction for nested objects."""
        value = data.get("value")

        # Test int extraction
        int_result = DictToData._extract_int_value(data)
        if value is None or value == "":
            assert int_result == 0
        elif isinstance(value, bool):
            assert int_result == 0
        else:
            try:
                expected_int = int(value)
                assert int_result == expected_int
            except (ValueError, TypeError):
                assert int_result == 0

        # Test float extraction
        float_result = DictToData._extract_float_value(data)
        if value is None or value == "":
            assert float_result == pytest.approx(0.0)
        elif isinstance(value, bool):
            assert float_result == pytest.approx(0.0)
        else:
            try:
                expected_float = float(value)
                assert float_result == pytest.approx(expected_float)
            except (ValueError, TypeError):
                assert float_result == pytest.approx(0.0)

    @given(
        st.one_of(
            qml_primitive_values(),
            qml_value_objects(),
            qml_blood_pressure_data(),
            qml_cholesterol_data(),
            qml_statins_data(),
            qml_drug_data(),
        )
    )
    def test_extract_helpers(self, data):
        """Test the _extract_int_value and _extract_float_value helper methods with various inputs."""
        # For primitive values or empty dicts, test direct extraction
        if not isinstance(data, dict) or "qt_type" not in data:
            self._test_primitive_extraction(data)
            self._test_primitive_with_default(data)
        # For value objects, test nested extraction
        elif "value" in data:
            self._test_dict_extraction(data)


if __name__ == "__main__":
    pytest.main(["-xvs", __file__])
