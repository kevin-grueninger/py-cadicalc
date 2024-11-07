"""Utility functions and classes for patient and medical data."""

# TODO implement loaders and validators
import logging
from dataclasses import dataclass, field
from datetime import date
from enum import Enum
from typing import Callable, Generic, TypeVar, Union

import pycountry_convert
import tomlkit
import tomlkit.items

import cadicalc.country as country
import cadicalc.resource as resource

T = TypeVar("T")
# comparable bound type
B = TypeVar("B", int, float)

TomlConvertibleType = Union[str, int, float, bool, list, dict]
tomlconvertible = (str, int, float, bool, list, dict)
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
    dict["TomlType", "TomlType"],
]


class TomlSerializable:
    """Base class for toml serialization."""

    def as_toml(self) -> TomlType | ValueError:
        """Return the object as a string for toml serialization."""
        ...


@dataclass
class MaybeUnknown(Generic[T], TomlSerializable):
    """Holds data that might be unknown.

    This is to signal that a None value is not equivalent to a `No` value.
    """

    data: T | None

    def as_toml(self) -> TomlType | ValueError:
        """Return the data as a string for toml serialization."""
        if self.data is None:
            return tomlkit.item("Unknown")
        if isinstance(self.data, TomlSerializable):
            toml_data = self.data.as_toml()
        elif isinstance(self.data, tomlconvertible):
            toml_data = tomlkit.item(self.data)
        else:
            raise ValueError(
                f"Data type {type(self.data)} not supported for toml serialization"
            )

        return toml_data


class Validator(Generic[T]):
    """Base class for validating data."""

    def validate(self, value: T) -> None | ValueError:
        """Validate the data."""
        ...


class RangeValidator(Generic[B], Validator[B]):
    """Validates data within a range."""

    def __init__(self, min_value: B, max_value: B, only_warning: bool = False):
        self.min_value = min_value
        self.max_value = max_value
        self.only_warning = only_warning

    def validate(self, value: B) -> ValueError | None:
        """Validate the data."""
        if not (self.min_value <= value <= self.max_value):
            logging.warning(
                "Value %s not in range %s - %s", value, self.min_value, self.max_value
            )
            if not self.only_warning:
                raise ValueError(
                    f"Value {value} not in range {self.min_value} - {self.max_value}"
                )


def range_validated_field(min_value: B, max_value: B, only_warning: bool = False) -> B:
    """Return a field with a range validator."""
    return field(
        metadata={"validator": (RangeValidator[B](min_value, max_value, only_warning))},
    )


def validated_field(validator: Validator[T]) -> None:
    """Return a field with a custom validator."""
    return field(default=None, metadata={"validator": validator})


def dataclass_field_name(obj, _field: str) -> str:  # noqa: ANN001
    """Return the name of the field in the dataclass."""
    return repr(obj.__dataclass_fields__[_field].type)


def dataclass_field_type_generic(obj, _field: str):  # noqa: ANN001, ANN201
    """Return the type of the field in the dataclass generics."""
    return obj.__dataclass_fields__[_field].type.__args__[0]


def convert_to_maybe_unknown(obj, _field: str, value) -> None:  # noqa: ANN001
    """Convert a field to a MaybeUnknown object if it was defined as such."""
    if (
        dataclass_field_name(obj, _field) == MaybeUnknown.__name__
    ):  # pylint: disable=no-member
        maybe_unknown_type = dataclass_field_type_generic(obj, _field)
        if value is None:
            obj.__dict__[_field] = MaybeUnknown[maybe_unknown_type](None)
        else:
            if isinstance(value, dict):
                value = {
                    k: (MaybeUnknown[maybe_unknown_type](v)) for k, v in value.items()
                }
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

    mg = "mg"
    g = "g"
    ml = "ml"

    def as_toml(self) -> str:
        """Return the dosage unit as a string for toml serialization."""
        return self.value


class TimeInterval(Enum):
    """Time interval of the drug."""

    day = "day"
    week = "week"
    month = "month"

    def as_toml(self) -> str:
        """Return the time interval as a string for toml serialization."""
        return self.value


class Concentration:
    """Concentration of the drug."""

    unit: DosageUnitName | None
    amount: TimeInterval | None

    def as_toml(self) -> str:
        """Return the concentration as a string for toml serialization."""
        return f"{self.amount} / {self.unit}"

    def __str__(self) -> str:
        return f"{self.amount} / {self.unit}"


@dataclass
class Dosage:
    """Dosage of the drug."""

    concentration: Concentration
    amount: int

    def as_toml(self) -> str:
        """Return the dosage as a string for toml serialization."""
        return f"{self.amount} {self.concentration.as_toml()}"

    def __str__(self) -> str:
        return f"{self.amount} {self.concentration}"


@dataclass
class Drug:
    """Drug details."""

    name: str | None
    dosage: Dosage | str | None
    producer: str | None

    # def __post_init__(self) -> None:
    #     if self.name is None:
    #         self.name = "Unknown"
    #     if self.producer is None:
    #         self.producer = "Unknown"
    #     if self.dosage is None:
    #         self.dosage = "Unknown"

    def as_toml(self) -> tomlkit.items.InlineTable:
        """Return the drug as a string for toml serialization."""
        table = tomlkit.inline_table()

        if isinstance(self.dosage, str):
            dosage_toml = "Unknown"
        elif isinstance(self.dosage, Dosage):
            dosage_toml = self.dosage.as_toml()
        else:
            dosage_toml = self.dosage
        table.update(
            {
                "name": self.name,
                "dosage": dosage_toml,
                "producer": self.producer,
            }
        )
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
            else:
                raise ValueError(
                    "Invalid value for Drug, expected InlineTable or False, but got True"
                )
        return Drug(
            name=value.get("name", "Unknown"),
            dosage=value.get("dosage", "Unknown"),
            producer=value.get("producer", "Unknown"),
        )

    def __str__(self) -> str:
        return f"{self.name} {self.dosage} {self} {self.producer}"


@dataclass
class Region:
    """Region of the patient."""

    region_name: str

    @staticmethod
    def get_region(region: country.Country) -> "Region | None":
        """Return the region from country name."""
        return Region(country.country_to_region(region.value))

    @staticmethod
    def from_country_code(country_code: country.CountryCode) -> "Region | None":
        """Return the region from a country code."""
        name = pycountry_convert.country_alpha2_to_country_name(country_code)
        return Region.get_region(name)

    def as_toml(self) -> str:
        """Return the region as a string for toml serialization."""
        return self.region_name

    def as_value_list(self) -> list[str]:
        """Return the region as a list for toml serialization."""
        return [self.region_name]

    @staticmethod
    def from_toml(value: str) -> "Region":
        """Return the region from a string."""
        return Region(
            region_name=value
        )  # TODO validate region name is in list of regions


height_field_validator = range_validated_field(0, 300)
weight_field_validator = range_validated_field(0, 800)
bmi_field_validator = range_validated_field(10, 200)


# Register Validators
_rm = resource.ResourceManager.instance()
_rm.add_resource("data/validators", {})  # type: ignore


def _register_validator(validator_key: str, validator: Callable[[T], bool]) -> None:
    _rm = resource.ResourceManager.instance()
    validators: dict = _rm["data/validators"]  # type: ignore
    validators[validator_key] = resource.CallableResource[T, bool](validator)


_register_validator(
    "cadicalc.patient.medical_data.Dob",
    lambda dob: isinstance(dob, date) and (0 < dob.year - date.today().year < 150),
)
_register_validator(
    "Height", lambda height: isinstance(height, int) and 0 < height < 300
)

_register_validator(
    "Weight", lambda weight: isinstance(weight, int) and 0 < weight < 800
)
