"""Extended property-based tests for QML to Python conversion with focus on error cases and edge scenarios."""

import re
from datetime import date
from enum import Enum
from typing import Optional

import pytest
from hypothesis import assume, given
from hypothesis import strategies as st
from hypothesis.strategies import composite

from cadicalc.gui.convert import DictToData, dict_to_data
from cadicalc.util import coerce_tri_state_bool
from cadicalc.patient import (
    BloodPressure,
    Cholesterol,
    Statins,
)


# Define additional sample enums for complex testing
class ComplexEnum(Enum):
    """More complex enum for testing."""

    OPTION_A = "option_a"
    OPTION_B = "option_b"
    OPTION_C = 1
    OPTION_D = 2.5
    OPTION_E = True


class TestErrorCases:
    """Test cases specifically focused on error handling and edge cases."""

    @given(st.text().filter(lambda x: not re.match(r"^\d{4}-\d{2}-\d{2}$", x)))
    def test_invalid_date_formats(self, invalid_date_str):
        """Test handling of invalid date string formats."""
        # Skip empty strings as they're handled differently
        assume(invalid_date_str != "")

        date_data = {"qt_type": "date", "value": invalid_date_str}
        result = dict_to_data(date_data)
        assert result is None  # Invalid dates should return None

    @given(
        st.dictionaries(
            keys=st.sampled_from(["qt_type", "value", "extra_field"]), values=st.text(), min_size=1
        )
    )
    def test_unexpected_fields(self, data_dict):
        """Test handling of dictionaries with unexpected fields."""
        try:
            # Process and verify it doesn't crash
            dict_to_data(data_dict)
            # We don't assert specific values here, just that it handles unexpected fields gracefully
        except Exception as e:
            pytest.fail(f"Failed to handle unexpected fields: {e}")

    @given(
        st.sampled_from(
            [
                {"qt_type": "BloodPressure"},  # Missing dict field
                {"qt_type": "BloodPressure", "dict": None},  # None dict
                {"qt_type": "BloodPressure", "dict": "not a dict"},  # Invalid dict type
                {"qt_type": "Cholesterol"},  # Missing dict field
                {"qt_type": "Cholesterol", "dict": None},  # None dict
                {"qt_type": "Cholesterol", "dict": "not a dict"},  # Invalid dict type
                {"qt_type": "Statins"},  # Missing dict field
                {"qt_type": "Statins", "dict": None},  # None dict
                {"qt_type": "Statins", "dict": "not a dict"},  # Invalid dict type
            ]
        )
    )
    def test_invalid_domain_objects(self, invalid_data):
        """Test handling of domain objects with invalid data."""
        try:
            result = dict_to_data(invalid_data)

            # Even with invalid data, we should get valid domain objects with default values
            if invalid_data.get("qt_type") == "BloodPressure":
                assert isinstance(result, BloodPressure)
                assert result.systolic == 0
                assert result.diastolic == 0
            elif invalid_data.get("qt_type") == "Cholesterol":
                assert isinstance(result, Cholesterol)
                assert result.total == 0
                assert result.hdl == 0
                assert result.ldl == 0
            elif invalid_data.get("qt_type") == "Statins":
                assert isinstance(result, Statins)
                assert not result.fluvastatin
                assert not result.pravastatin
                assert not result.simvastatin
                assert not result.atorvastatin
                assert not result.lovastatin
                assert not result.rosuvastatin
        except Exception as e:
            pytest.fail(f"Failed to handle invalid domain object: {e}")

    @given(
        st.fixed_dictionaries(
            {
                "qt_type": st.just("Enum"),
                "value": st.one_of(
                    st.text().filter(lambda x: not x.isdigit()),  # Non-numeric strings
                    st.floats(allow_nan=False, allow_infinity=False).filter(
                        lambda x: x != int(x) if x.is_integer() else True
                    ),  # Non-integer floats
                    st.lists(st.integers(), min_size=1),  # Lists
                    st.dictionaries(
                        keys=st.text(min_size=1), values=st.integers(), min_size=1
                    ),  # Dictionaries
                    st.binary(min_size=1),  # Binary data
                ),
            }
        )
    )
    def test_invalid_enum_values(self, enum_data):
        """Test conversion of invalid enum values."""
        try:
            with pytest.raises(ValueError):
                dict_to_data(enum_data, ComplexEnum)
        except Exception as e:
            pytest.fail(f"Failed enum test: {e}")


class TestTriStateBoolHandling:
    """Regression tests for tri-state boolean conversions."""

    @pytest.mark.parametrize(
        "token,expected",
        [
            ("yes", True),
            ("no", False),
            ("unknown", None),
            ("ja", True),
            ("nein", False),
            ("unbekannt", None),
            ("", None),
        ],
    )
    def test_dict_to_data_tri_state_strings(self, token: str, expected: Optional[bool]) -> None:
        data = {"qt_type": "bool", "value": token}
        assert dict_to_data(data) is expected

    def test_dict_to_data_expected_type_bool_defaults_on_unknown(self) -> None:
        data = {"qt_type": "bool", "value": "unknown"}
        assert dict_to_data(data, expected_type=bool) is False


@composite
def deeply_nested_data(draw):
    """Generate deeply nested data structures that mix various types."""
    depth = draw(st.integers(min_value=1, max_value=5))
    return draw(_generate_nested_data(depth))


def _generate_nested_data(depth):
    """Helper to recursively generate nested data."""
    if depth <= 0:
        return st.one_of(
            st.integers(),
            st.floats(allow_nan=False, allow_infinity=False),
            st.text(),
            st.booleans(),
            st.none(),
        )

    return st.one_of(
        # Dict with primitive values
        st.dictionaries(
            keys=st.text(min_size=1),
            values=st.one_of(
                st.integers(),
                st.floats(allow_nan=False, allow_infinity=False),
                st.text(),
                st.booleans(),
                st.none(),
            ),
            min_size=1,
            max_size=5,
        ),
        # Dict with a "value" field (like QML value objects)
        st.fixed_dictionaries(
            {
                "qt_type": st.sampled_from(["int", "double", "string", "bool", "date"]),
                "value": st.one_of(
                    st.integers(),
                    st.floats(allow_nan=False, allow_infinity=False),
                    st.text(),
                    st.booleans(),
                    st.none(),
                ),
            }
        ),
        # Recursive dicts (deeper nesting)
        st.dictionaries(
            keys=st.text(min_size=1),
            values=_generate_nested_data(depth - 1),
            min_size=1,
            max_size=3,
        ),
    )


class TestComplexNesting:
    """Tests focusing on complex nested data structures."""

    @given(deeply_nested_data())
    def test_complex_nesting(self, nested_data):
        """Test handling of deeply nested, complex data structures."""
        # Just verify it doesn't crash and returns something reasonable
        result = dict_to_data(nested_data)

        # Examine the structure and ensure it's consistent with what we expect
        # - Primitive values should remain primitive
        # - Dicts should be processed recursively
        # - Proper QML objects should be converted to their Python equivalents
        if not isinstance(nested_data, dict):
            assert result == nested_data
        elif "qt_type" in nested_data and "value" in nested_data:
            # Check that QML value objects are handled appropriately
            qt_type = nested_data["qt_type"]
            value = nested_data["value"]

            # Different handling based on qt_type
            if qt_type == "int":
                if value is None or value == "":
                    assert result == 0
                else:
                    try:
                        assert result == int(value)
                    except (ValueError, TypeError):
                        assert result == 0
            elif qt_type == "double":
                if value is None or value == "":
                    assert result == 0.0
                else:
                    try:
                        assert result == pytest.approx(float(value))
                    except (ValueError, TypeError):
                        assert result == 0.0
            elif qt_type in ("string", "str"):
                if value is None:
                    assert result == ""
                else:
                    assert result == str(value)
            elif qt_type in ("bool", "Boolean"):
                if isinstance(value, str):
                    try:
                        expected_bool = coerce_tri_state_bool(value)
                    except ValueError:
                        lower_value = value.lower()
                        if lower_value in ("false", "f", "no", "n", "0"):
                            expected_bool = False
                        elif lower_value in ("true", "t", "yes", "y", "1"):
                            expected_bool = True
                        else:
                            expected_bool = None
                    assert result is expected_bool
                elif value is None:
                    assert result is None
                else:
                    assert result is bool(value)
            elif qt_type == "date" and isinstance(value, str):
                try:
                    # Only validate date format if it looks like ISO format
                    if re.match(r"^\d{4}-\d{2}-\d{2}$", value):
                        year, month, day = map(int, value.split("-"))
                        expected = date(year, month, day)
                        assert result == expected
                except Exception:
                    assert result is None


@composite
def invalid_type_data(draw):
    """Generate invalid data types that could break conversion."""
    return draw(
        st.one_of(
            # Invalid qt_type values
            st.fixed_dictionaries(
                {
                    "qt_type": st.text().filter(
                        lambda x: x
                        not in [
                            "int",
                            "double",
                            "string",
                            "str",
                            "bool",
                            "Boolean",
                            "date",
                            "Enum",
                            "Drug",
                            "BloodPressure",
                            "Cholesterol",
                            "Statins",
                            "Diuretics",
                            "EmbolicVascularOcclusion",
                            "HeartInsufficiency",
                        ]
                    ),
                    "value": st.one_of(st.integers(), st.text(), st.booleans()),
                }
            ),
            # Data structures that are neither dicts nor primitives
            st.lists(st.integers()),
            st.sets(st.integers()),
            st.tuples(st.integers(), st.text()),
            st.binary(),
            # Functions and other non-serializable objects
            st.just(lambda x: x),
            st.just(object()),
        )
    )


class TestTypeErrorHandling:
    """Tests focusing on handling of invalid types."""

    @given(invalid_type_data())
    def test_invalid_types(self, invalid_data):
        """Test that the conversion gracefully handles invalid input types."""
        # For truly invalid inputs, dict_to_data should return None
        # For lists and other containers, it might try to convert them
        # We're mostly checking it doesn't crash
        try:
            result = dict_to_data(invalid_data)
            # Functions and complex objects should return None
            if callable(invalid_data) or (
                hasattr(invalid_data, "__class__")
                and invalid_data.__class__.__name__
                not in ["int", "float", "str", "bool", "dict", "list", "set", "tuple", "bytes"]
            ):
                assert result is None
        except Exception as e:
            # If an exception is raised, we want to make sure it's one we expect
            # and not a deeper bug
            pytest.fail(f"Unexpected exception: {e}")


class TestHelperFunctions:
    """Tests focusing on internal helper functions."""

    @given(
        st.one_of(
            st.none(),
            st.integers(),
            st.floats(allow_nan=False, allow_infinity=False),
            st.text(),
            st.booleans(),
            st.dictionaries(
                keys=st.text(min_size=1),
                values=st.one_of(
                    st.integers(),
                    st.floats(allow_nan=False, allow_infinity=False),
                    st.text(),
                    st.booleans(),
                    st.none(),
                ),
                min_size=0,
                max_size=5,
            ),
            st.dictionaries(
                keys=st.just("value"),
                values=st.one_of(
                    st.integers(),
                    st.floats(allow_nan=False, allow_infinity=False),
                    st.text(),
                    st.booleans(),
                    st.none(),
                ),
                min_size=1,
                max_size=1,
            ),
        )
    )
    def test_extract_value_functions(self, test_data):
        """Test the _extract_int_value and _extract_float_value functions with various inputs."""
        # These extract functions are critical and should handle any input type

        # Test int extraction with default value
        default_int = 999
        int_result = DictToData._extract_int_value(test_data, default=default_int)

        # Test float extraction with default value
        default_float = 99.9
        float_result = DictToData._extract_float_value(test_data, default=default_float)

        # Validate results
        if test_data is None:
            assert int_result == default_int
            assert float_result == pytest.approx(default_float)
        elif isinstance(test_data, dict) and "value" in test_data:
            value = test_data["value"]
            if value is None:
                assert int_result == default_int
                assert float_result == pytest.approx(default_float)
            elif isinstance(value, bool):
                # Boolean values should be converted to 0/0.0
                assert int_result == 0
                assert float_result == pytest.approx(0.0)
            else:
                try:
                    assert int_result == int(value)
                except (ValueError, TypeError):
                    assert int_result == default_int

                try:
                    assert float_result == pytest.approx(float(value))
                except (ValueError, TypeError):
                    assert float_result == pytest.approx(default_float)
        elif isinstance(test_data, dict):
            # Regular dict without value field
            assert int_result == default_int
            assert float_result == pytest.approx(default_float)
        elif isinstance(test_data, bool):
            # Booleans are a special case - our implementation should return 0/0.0
            assert int_result == 0
            assert float_result == pytest.approx(0.0)
        else:
            # Regular primitive value
            try:
                assert int_result == int(test_data)
            except (ValueError, TypeError):
                assert int_result == default_int

            try:
                assert float_result == pytest.approx(float(test_data))
            except (ValueError, TypeError):
                assert float_result == pytest.approx(default_float)


class TestFuzzing:
    """Advanced fuzzing tests to find edge cases."""

    @given(st.text().map(lambda x: {"qt_type": x, "value": x}))
    def test_strange_value_representations(self, data):
        """Test strange and unusual value representations."""
        # Just check that it doesn't crash, we're not verifying specific values
        try:
            dict_to_data(data)
        except Exception as e:
            pytest.fail(f"Failed to handle strange values: {e}")

    @pytest.mark.parametrize(
        "test_data, expected_result",
        [
            ({"qt_type": "int", "value": "-0"}, 0),
            ({"qt_type": "double", "value": "-0.0"}, 0.0),
            ({"qt_type": "int", "value": "0xff"}, 255),  # Hex should be supported
            ({"qt_type": "double", "value": "1e10"}, 10000000000.0),
            ({"qt_type": "bool", "value": "0"}, False),  # String "0" should be falsy in context
            ({"qt_type": "bool", "value": "false"}, False),  # String "false" should be falsy
            ({"qt_type": "bool", "value": "False"}, False),  # String "False" should be falsy
        ],
    )
    def test_specific_edge_cases(self, test_data, expected_result):
        """Test specific edge cases for value representations."""
        result = dict_to_data(test_data)

        if isinstance(expected_result, float):
            assert result == pytest.approx(expected_result)
        else:
            assert result == expected_result


if __name__ == "__main__":
    pytest.main(["-xvs", __file__])
