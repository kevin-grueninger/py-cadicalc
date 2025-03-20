"""Property based tests for GUI functions."""

from datetime import date
from enum import Enum
from typing import Any, Optional, Type

from click import option
import hypothesis.strategies as st
from hypothesis import assume, given
from dataclasses import dataclass

from cadicalc import gui, util
from cadicalc.country import Region
from cadicalc.medical_data import Dob


def is_valid_qt_type(type_name: str) -> bool:
    """Check if a type name is a valid Qt type."""
    return type_name in [
        "int",
        "float",
        "str",
        "bool",
        "datetime",
        "date",
        "Enum",
        "dict",
        "list",
        "NoneType",
    ]


def is_valid_dict_data(data: dict) -> bool:
    """Check if a dictionary contains valid data for Qt."""
    return all(
        isinstance(key, str) and isinstance(value, (dict, list, str, int, float, bool))
        for key, value in data.items()
    )


class TestEnum(Enum):
    """Test enum for testing."""

    A = "a"
    B = "b"
    C = "c"


@dataclass
class TestAnnotatedClass(util.AsDict):
    """Test class with annotations for testing dict conversion."""

    integer_field: int
    string_field: str
    optional_field: Optional[int]


@dataclass
class TestAsDict(util.AsDict):
    """Test AsDict implementation."""

    value: int
    name: str
    optional: Optional[float] = None


# Strategies for generating test data
@st.composite
def enum_strategy(draw) -> Enum:
    """Generate an enum value."""
    return draw(st.sampled_from([TestEnum.A, TestEnum.B, TestEnum.C]))


@st.composite
def region_strategy(draw) -> Region:
    """Generate a region value."""
    return draw(st.sampled_from(list(Region.__members__.values())))


@st.composite
def dob_strategy(draw) -> Dob:
    """Generate a date of birth."""
    d = draw(st.dates(min_value=date(1900, 1, 1), max_value=date(2023, 12, 31)))
    return Dob(d)


@st.composite
def simple_value_strategy(draw) -> Any:
    """Generate a simple value (int, float, str, bool, date, datetime)."""
    return draw(
        st.one_of(
            st.integers(),
            st.floats(allow_infinity=False, allow_nan=False),
            st.text(),
            st.booleans(),
            st.dates(),
            st.datetimes(),
        )
    )


@st.composite
def nested_dict_strategy(draw, max_depth=3) -> dict:
    """Generate a nested dictionary."""
    if max_depth <= 0:
        return draw(
            st.dictionaries(
                st.text(min_size=1),
                simple_value_strategy(),
                max_size=5,
            )
        )

    return draw(
        st.dictionaries(
            st.text(min_size=1),
            st.one_of(
                simple_value_strategy(),
                st.lists(simple_value_strategy(), max_size=3),
                st.recursive(
                    simple_value_strategy(),
                    lambda s: st.dictionaries(st.text(min_size=1), s, max_size=2),
                    max_leaves=5,
                ),
            ),
            max_size=3,
        )
    )


@st.composite
def annotated_class_strategy(draw) -> TestAnnotatedClass:
    """Generate a TestAnnotatedClass instance."""
    return TestAnnotatedClass(
        integer_field=draw(st.integers()),
        string_field=draw(st.text()),
        optional_field=draw(st.one_of(st.none(), st.integers())),
    )


@st.composite
def asdict_strategy(draw) -> TestAsDict:
    """Generate a TestAsDict instance."""
    return TestAsDict(
        value=draw(st.integers()),
        name=draw(st.text()),
        optional=draw(st.one_of(st.none(), st.floats(allow_infinity=False, allow_nan=False))),
    )


class TestGui:
    """Tests for GUI functions."""

    @given(simple_value_strategy())
    def test_resolve_qt_type_simple(self, value: Any) -> None:
        """Test _resolve_qt_type with simple types."""
        type_name = gui._resolve_qt_type(value)
        assert isinstance(type_name, str)
        assert is_valid_qt_type(type_name)

    @given(enum_strategy())
    def test_resolve_qt_type_enum(self, value: Enum) -> None:
        """Test _resolve_qt_type with enum types."""
        type_name = gui._resolve_qt_type(value)
        assert type_name == "TestEnum"

    @given(region_strategy())
    def test_resolve_qt_type_region(self, value: Region) -> None:
        """Test _resolve_qt_type with Region enum."""
        type_name = gui._resolve_qt_type(value)
        assert type_name == "Region"

    @given(dob_strategy())
    def test_resolve_qt_type_dob(self, value: Dob) -> None:
        """Test _resolve_qt_type with Dob type."""
        type_name = gui._resolve_qt_type(value)
        assert type_name == "Dob"

    @given(simple_value_strategy())
    def test_data_to_dict_simple(self, value: Any) -> None:
        """Test _data_to_dict with simple values."""
        result = gui._data_to_dict(value, "test")
        assert isinstance(result, dict)
        assert "qt_type" in result
        assert "value" in result
        assert is_valid_qt_type(result["qt_type"])

    @given(enum_strategy())
    def test_data_to_dict_enum(self, value: Enum) -> None:
        """Test _data_to_dict with enum values."""
        result = gui._data_to_dict(value, "test")
        assert isinstance(result, dict)
        assert "qt_type" in result
        assert result["qt_type"] == "Enum"
        assert "value" in result
        assert "variants" in result
        assert isinstance(result["variants"], list)

    @given(region_strategy())
    def test_data_to_dict_region(self, value: Region) -> None:
        """Test _data_to_dict with Region enum."""
        result = gui._data_to_dict(value, "test")
        assert isinstance(result, dict)
        assert "qt_type" in result
        assert result["qt_type"] == "Enum"
        assert "value" in result
        assert "variants" in result
        assert isinstance(result["variants"], list)

    @given(dob_strategy())
    def test_data_to_dict_dob(self, value: Dob) -> None:
        """Test _data_to_dict with Dob type."""
        result = gui._data_to_dict(value, "test")
        assert isinstance(result, dict)
        assert "qt_type" in result
        assert result["qt_type"] == "date"
        assert "value" in result
        assert isinstance(result["value"], dict)
        assert all(k in result["value"] for k in ["day", "month", "year"])

    @given(nested_dict_strategy())
    def test_data_to_dict_nested(self, value: dict) -> None:
        """Test _data_to_dict with nested dictionaries."""
        assume(is_valid_dict_data(value))
        result = gui._data_to_dict(value, "test")
        assert isinstance(result, dict)
        assert "qt_type" in result
        assert "dict" in result
        assert isinstance(result["dict"], dict)
        assert "origin" in result

    @given(annotated_class_strategy())
    def test_data_to_dict_annotated(self, value: TestAnnotatedClass) -> None:
        """Test _data_to_dict with annotated class."""
        result = gui._data_to_dict({"test": value}, "test")
        assert isinstance(result, dict)
        assert "qt_type" in result
        assert result["qt_type"] == "dict"
        assert "dict" in result
        assert "test" in result["dict"]
        assert isinstance(result["dict"]["test"], dict)
        # Check the fields of the annotated class
        # integer_field
        assert "integer_field" in result["dict"]["test"]["dict"]
        integer_field = result["dict"]["test"]["dict"]["integer_field"]
        assert "qt_type" in integer_field
        assert integer_field["qt_type"] == "int"

        # string_field
        assert "string_field" in result["dict"]["test"]["dict"]
        string_field = result["dict"]["test"]["dict"]["string_field"]
        assert "qt_type" in string_field
        assert string_field["qt_type"] == "str"

        # optional_field
        assert "optional_field" in result["dict"]["test"]["dict"]
        option_field = result["dict"]["test"]["dict"]["optional_field"]
        assert "qt_type" in option_field
        assert option_field["qt_type"] == "int"

    @given(asdict_strategy())
    def test_data_to_dict_asdict(self, value: TestAsDict) -> None:
        """Test _data_to_dict with AsDict class."""
        result = gui._data_to_dict(value, "test")
        assert isinstance(result, dict)
        assert "qt_type" in result
        assert result["qt_type"] == "TestAsDict"
        assert "dict" in result
        assert isinstance(result["dict"], dict)
        assert "origin" in result
        assert all(k in result["dict"] for k in ["value", "name", "optional"])

    @given(st.none())
    def test_data_to_dict_none(self, value: None) -> None:
        """Test _data_to_dict with None value."""
        result = gui._data_to_dict(value, "test")
        assert isinstance(result, dict)
        assert "qt_type" in result
        assert result["qt_type"] == "NoneType"
        assert "value" in result
        assert result["value"] is None

    @given(st.none(), st.sampled_from([int, str, float, bool]))
    def test_data_to_dict_none_with_type(self, value: None, type_hint: Type) -> None:
        """Test _data_to_dict with None value and type hint."""
        result = gui._data_to_dict(value, "test", type_hint)
        assert isinstance(result, dict)
        assert "qt_type" in result
        assert result["qt_type"] == type_hint.__name__
        assert "value" in result
        assert result["value"] is None
