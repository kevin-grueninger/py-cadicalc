"""Test functions from the util module."""

from typing import Generic, Optional, TypeVar, Union

from cadicalc.util import TimeInterval, get_type_name


class TestTime:
    """Tests for the TimeInterval enum."""

    def test_convert_day_to_week(self) -> None:
        assert TimeInterval.day.convert(TimeInterval.week) == 7

    def test_convert_day_to_month(self) -> None:
        assert TimeInterval.day.convert(TimeInterval.month) == 30

    def test_convert_week_to_day(self) -> None:
        assert TimeInterval.week.convert(TimeInterval.day) == 1 / 7

    def test_convert_week_to_month(self) -> None:
        assert TimeInterval.week.convert(TimeInterval.month) == 4

    def test_convert_month_to_day(self) -> None:
        assert TimeInterval.month.convert(TimeInterval.day) == 1 / 30

    def test_convert_month_to_week(self) -> None:
        assert TimeInterval.month.convert(TimeInterval.week) == 1 / 4


class TestGetTypeName:
    """Test type name retrieval."""

    def test_get_type_name_int(self) -> None:
        assert get_type_name(int) == "int"

    def test_get_type_name_list_of_int(self) -> None:
        assert get_type_name(list[int]) == "list[int]"

    def test_get_type_name_union(self) -> None:
        assert get_type_name(Union[int, str]) == "Union[int, str]"

    def test_get_type_name_optional(self) -> None:
        assert get_type_name(Optional[int]) == "Union[int, NoneType]"

    def test_get_type_name_custom_class(self) -> None:
        class CustomClass:
            pass

        assert get_type_name(CustomClass) == "CustomClass"

    def test_generic_class(self) -> None:
        T = TypeVar("T")

        class GenericClass(Generic[T]):
            pass

        assert get_type_name(GenericClass[int]) == "GenericClass[int]"

    def test_test_union_type(self) -> None:
        assert get_type_name(int | str) == "int | str"
        assert get_type_name(int | str | float) == "int | str | float"
