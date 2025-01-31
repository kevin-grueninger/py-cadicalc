"""Utility functions for the cadicalc package."""

# TODO implement loaders and validators
import logging
from dataclasses import Field, dataclass, field
from datetime import date, datetime
from enum import Enum
from types import NoneType, UnionType
from typing import Any, Generic, Literal, Self, TypeVar, Union, get_args, get_origin

import aenum
import tomlkit
import tomlkit.items


class AsDict:
    """Mixin class for dataclasses to convert to a dictionary."""

    def as_dict(self) -> dict[str, Any]:
        """Return the dataclass as a dictionary."""
        return self.__dict__


SimpleTableType = Union[str, int, float, bool, date, datetime, Enum, aenum.Enum, NoneType]
simple_table_types = (str, int, float, bool, date, datetime, Enum, aenum.Enum, NoneType)


class AsSimpleTableData:
    """Mixin class for dataclasses to convert to a simple built-in type."""

    def as_simple_table_data(self) -> SimpleTableType:
        """Return the dataclass as a list of values."""
        ...


def flatten_list(nested_list: list) -> list:
    """Flatten a list of lists recursively."""
    flattened_list = []
    for v in nested_list:
        if isinstance(v, list):
            flattened_list.extend(flatten_list(v))
        else:
            flattened_list.append(v)
    return flattened_list


def flatten_dict_to_list(d: dict) -> list:
    """Flatten a dictionary to a list of values recursively."""
    flattened_list = []
    for v in d.values():
        if isinstance(v, dict):
            flattened_list.extend(flatten_dict_to_list(v))
        else:
            flattened_list.append(v)
    return flattened_list


T = TypeVar("T")
# comparable bound type
B = TypeVar("B", int, float)

TomlConvertibleType = Union[str, int, float, bool, list, dict, date, datetime]
tomlconvertible = (str, int, float, bool, list, dict, date, datetime)
TomlType = Union[
    tomlkit.items.String,
    tomlkit.items.Integer,
    tomlkit.items.Float,
    tomlkit.items.Bool,
    tomlkit.items.Array,
    tomlkit.items.Table,
    tomlkit.items.InlineTable,
    tomlkit.items.DateTime,
    tomlkit.items.AoT,
    tomlkit.items.Date,
    dict["TomlType", "TomlType"],
]


class TomlSerializable:
    """Base class for toml serialization."""

    def as_toml(self) -> TomlType | ValueError:
        """Return the object as a string for toml serialization."""
        raise NotImplementedError


def is_toml_serializable(obj: object) -> bool:
    """Check if an object is toml serializable."""
    return isinstance(obj, TomlSerializable) or (
        hasattr(obj, "as_toml") and callable(obj.as_toml)  # type: ignore
    )


@dataclass
class MaybeUnknown(Generic[T], TomlSerializable):
    """Holds data that might be unknown.

    This is to signal that a None value is not equivalent to a `No` value.
    """

    data: T | None
    _type_info: str | None = None

    def __post_init__(self):
        if self.data is not None:
            self._type_info = resolve_type(type(self.data)).split(".")[-1]
        else:
            self._type_info = (
                resolve_type(self.__orig_class__).split(".")[-1]
                if hasattr(self, "__orig_class__")
                else None
            )

    def as_toml(self) -> TomlType | ValueError:
        """Return the data as a string for toml serialization."""
        if self.data is None:
            return tomlkit.item("Unknown")
        if is_toml_serializable(self.data):
            toml_data = self.data.as_toml()  # type: ignore
        elif isinstance(self.data, tomlconvertible):
            toml_data = tomlkit.item(self.data)
        else:
            raise ValueError(f"Data type {type(self.data)} not supported for toml serialization")

        return toml_data

    def __bool__(self):
        return self.data is not None or bool(self.data)


class Validator(Generic[T]):
    """Base class for validating data."""

    # pylint: disable=unused-argument
    def validate(self, value: T) -> None | ValueError:
        """Validate the data."""
        raise NotImplementedError


class RangeValidator(Generic[B], Validator[B]):
    """Validates data within a range."""

    def __init__(self, min_value: B, max_value: B, only_warning: bool = False):
        self.min_value = min_value
        self.max_value = max_value
        self.only_warning = only_warning

    def validate(self, value: B) -> ValueError | None:
        """Validate the data."""
        if not self.min_value <= value <= self.max_value:
            logging.warning("Value %s not in range %s - %s", value, self.min_value, self.max_value)
            if not self.only_warning:
                raise ValueError(f"Value {value} not in range {self.min_value} - {self.max_value}")


def range_validated_field(min_value: B, max_value: B, only_warning: bool = False) -> Field:
    """Return a field with a range validator."""
    return field(
        metadata={"validator": (RangeValidator[B](min_value, max_value, only_warning))},  # type: ignore
    )


def validated_field(validator: Validator[T]) -> Field:
    """Return a field with a custom validator."""
    # ? Why is this an error?, field returns a Field object
    return field(default=None, metadata={"validator": validator})  # type: ignore


def dataclass_field_name(obj, _field: str) -> str:  # noqa: ANN001
    """Return the name of the field in the dataclass."""
    return repr(obj.__dataclass_fields__[_field].type)


def dataclass_field_type_generic(obj, _field: str):  # noqa: ANN001, ANN201
    """Return the type of the field in the dataclass generics."""
    return obj.__dataclass_fields__[_field].type.__args__[0]


def convert_to_maybe_unknown(obj, _field: str, value) -> None:  # noqa: ANN001
    """Convert a field to a MaybeUnknown object if it was defined as such."""
    if dataclass_field_name(obj, _field) == MaybeUnknown.__name__:  # pylint: disable=no-member
        maybe_unknown_type = dataclass_field_type_generic(obj, _field)
        if value is None:
            obj.__dict__[_field] = MaybeUnknown[maybe_unknown_type](None)
        else:
            if isinstance(value, dict):
                value = {k: (MaybeUnknown[maybe_unknown_type](v)) for k, v in value.items()}
            elif isinstance(value, list):
                value = [(MaybeUnknown[maybe_unknown_type](v)) for v in value]
            else:
                value = MaybeUnknown[maybe_unknown_type](value)
            obj.__dict__[_field] = value


def check_all_maybe_unknown(obj) -> None:  # noqa: ANN001
    """Check and set all fields to MaybeUnknown if they were defined as such."""
    for _field, value in obj.__dict__.items():
        convert_to_maybe_unknown(obj, _field, value)


class DosageUnitName(Enum):
    """Dosage unit of the drug."""

    mg = "mg"  # pylint: disable=invalid-name
    g = "g"  # pylint: disable=invalid-name
    ml = "ml"  # pylint: disable=invalid-name

    def as_toml(self) -> str:
        """Return the dosage unit as a string for toml serialization."""
        return self.value

    def __str__(self) -> str:
        return self.value


class TimeInterval(Enum):
    """Time interval of the drug."""

    day = "day"  # pylint: disable=invalid-name
    week = "week"  # pylint: disable=invalid-name
    month = "month"  # pylint: disable=invalid-name

    def as_toml(self) -> str:
        """Return the time interval as a string for toml serialization."""
        return self.value

    def __str__(self) -> str:
        return self.value

    def convert(self, to: Self):
        """Convert the time interval to another time interval."""
        """
        1  1/7 1/30
        7    1    4
        30 1/4    1
        """
        if self == TimeInterval.day:
            if to.value == "week":
                return 7
            if to.value == "month":
                return 30
        if self == TimeInterval.week:
            if to.value == "day":
                return 1 / 7
            if to.value == "month":
                return 4
        if self == TimeInterval.month:
            if to.value == "day":
                return 1 / 30
            if to.value == "week":
                return 1 / 4
        return 1


@dataclass
class Concentration(AsDict):
    """Concentration of the drug."""

    unit: DosageUnitName | None
    time: TimeInterval | None

    def __post_init__(self):
        if self.unit is None:
            self.unit = DosageUnitName.g
        if self.time is None:
            self.time = TimeInterval.day

    def as_toml(self) -> str:
        """Return the concentration as a string for toml serialization."""
        return f"{self.unit} / {self.time}"

    def __str__(self) -> str:
        return f"{self.unit} / {self.time} "

    @staticmethod
    def from_toml(value: str) -> "Concentration":
        """Return the concentration from a string."""
        if value in ["Unknown", "None"]:
            return Concentration(None, None)
        parts = value.split(" / ")
        if len(parts) != 2:
            raise ValueError(f"Invalid concentration format: {value}")
        unit, time = parts
        return Concentration(DosageUnitName(unit), TimeInterval(time))


@dataclass
class Dosage(AsDict):
    """Dosage of the drug."""

    concentration: Concentration
    amount: int

    def as_toml(self) -> str:
        """Return the dosage as a string for toml serialization."""
        return f"{self.amount} {self.concentration.as_toml()}"

    def __str__(self) -> str:
        return f"{self.amount} {self.concentration}"

    @staticmethod
    def from_toml(value: str) -> "Dosage":
        """Return the dosage from a string."""
        if value in ["Unknown", "None"]:
            return Dosage(Concentration(None, None), 0)
        amount, *concentration = value.split(" ")
        concentration = " ".join(concentration)
        return Dosage(Concentration.from_toml(concentration), int(amount))


@dataclass
class Drug(AsDict):
    """Drug details."""

    name: str | None
    dosage: Dosage | None
    producer: str | None

    def __post_init__(self):
        if self.dosage is None:
            self.dosage = Dosage(Concentration(None, None), 0)

    def as_toml(self) -> tomlkit.items.InlineTable:
        """Return the drug as a string for toml serialization."""
        table = tomlkit.inline_table()

        if self.dosage is not None:
            dosage_toml = self.dosage.as_toml()
        else:
            dosage_toml = None

        if self.name is not None:
            table["name"] = self.name
        if dosage_toml is not None:
            table["dosage"] = dosage_toml
        if self.producer is not None:
            table["producer"] = self.producer
        return table

    def as_value_list(self) -> list[str]:
        """Return the drug as a list for toml serialization."""
        return [str(self.name), str(self.dosage), str(self.producer)]

    @staticmethod
    def from_toml(value: tomlkit.items.InlineTable | bool) -> "Drug":
        """Return the drug from a string."""
        if isinstance(value, bool):
            if value is False:
                return Drug(None, None, None)
            raise ValueError("Invalid value for Drug, expected InlineTable or False, but got True")
        dosage_value = value.get("dosage", None)
        if dosage_value is None:
            dosage = None
        else:
            dosage = Dosage.from_toml(dosage_value)

        return Drug(
            name=value.get("name", None),
            dosage=dosage,
            producer=value.get("producer", None),
        )

    def convert_dosage(
        self, duration: Literal["day", "week", "month"] | TimeInterval
    ) -> int | float:
        """Convert the dosage to a different duration."""
        if isinstance(duration, str):
            duration = TimeInterval(duration)
        if (
            self.dosage is None
            or self.dosage.concentration is None
            or self.dosage.concentration.time is None
        ):
            return 0

        return self.dosage.amount * self.dosage.concentration.time.convert(duration)

    def __str__(self) -> str:
        return f"{self.name} {self.dosage} {self.producer}"


height_field_validator = range_validated_field(0, 300)
weight_field_validator = range_validated_field(0, 800)
bmi_field_validator = range_validated_field(10, 200)


def get_type_name(t: Union[type, UnionType]) -> str:
    """Return the name of the type or union type.

    Args:
        t: The type or union type to get the name of.

    Returns:
        The name of the type or union type as a string.
    """
    if hasattr(t, "__name__"):
        if hasattr(t, "__origin__") and hasattr(t, "__args__"):
            args = ", ".join(get_type_name(arg) for arg in t.__args__)
            return f"{t.__origin__.__name__}[{args}]"  # type: ignore
        return t.__name__  # type: ignore
    elif isinstance(t, UnionType):
        return " | ".join([get_type_name(x) for x in t.__args__])
    elif hasattr(t, "__module__") and hasattr(t, "__qualname__"):
        module = t.__module__
        qualname = t.__qualname__
        return f"{module}.{qualname}"
    return str(t)


# Define the primitive types
PrimitiveTypes = (int, float, str, bool, date)


def resolve_type(t: Union[type, UnionType]) -> str:
    """Recursively resolve the type until a primitive field is found.

    Args:
        t: The type or union type to resolve.

    Returns:
        The resolved type name as a string.
    """
    if get_origin(t) is not None:
        origin = get_origin(t)
        args = get_args(t)
        if origin and args:
            resolved_args = ", ".join(resolve_type(arg) for arg in args)
            return f"{origin.__name__}[{resolved_args}]"
    if isinstance(t, PrimitiveTypes):
        return t.__name__
    if hasattr(t, "__args__"):
        return " | ".join(resolve_type(arg) for arg in t.__args__)
    if hasattr(t, "__module__") and hasattr(t, "__qualname__"):
        module = t.__module__
        qualname = t.__qualname__
        return f"{module}.{qualname}"
    return get_type_name(t)


def get_enum_values(t: Enum) -> list[str]:
    """Return the values of an enum type.

    Args:
        t: The enum type to get the values of.

    Returns:
        The values of the enum type as a list of strings.
    """
    return t.__class__._member_names_
