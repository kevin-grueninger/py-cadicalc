import cadicalc.country as country
import tomlkit.items
from _typeshed import Incomplete
from dataclasses import dataclass
from enum import Enum
from typing import Generic, TypeVar

T = TypeVar("T")
B = TypeVar("B", int, float)
TomlConvertibleType = str | int | float | bool | list | dict
tomlconvertible: Incomplete
TomlType: Incomplete

class TomlSerializable:
    """Base class for toml serialization."""
    def as_toml(self) -> TomlType | ValueError:
        """Return the object as a string for toml serialization."""

@dataclass
class MaybeUnknown(Generic[T], TomlSerializable):
    """Holds data that might be unknown.

    This is to signal that a None value is not equivalent to a `No` value.
    """

    data: T | None
    def as_toml(self) -> TomlType | ValueError:
        """Return the data as a string for toml serialization."""

class Validator(Generic[T]):
    """Base class for validating data."""
    def validate(self, value: T) -> None | ValueError:
        """Validate the data."""

class RangeValidator(Generic[B], Validator[B]):
    """Validates data within a range."""

    min_value: Incomplete
    max_value: Incomplete
    only_warning: Incomplete
    def __init__(self, min_value: B, max_value: B, only_warning: bool = False) -> None: ...
    def validate(self, value: B) -> ValueError | None:
        """Validate the data."""

def range_validated_field(min_value: B, max_value: B, only_warning: bool = False) -> B:
    """Return a field with a range validator."""

def validated_field(validator: Validator[T]) -> None:
    """Return a field with a custom validator."""

def dataclass_field_name(obj, _field: str) -> str:
    """Return the name of the field in the dataclass."""

def dataclass_field_type_generic(obj, _field: str):
    """Return the type of the field in the dataclass generics."""

def convert_to_maybe_unknown(obj, _field: str, value) -> None:
    """Convert a field to a MaybeUnknown object if it was defined as such."""

def check_all_maybe_unknown(obj) -> None:
    """Check and set all fields to MaybeUnknown if they were defined as such."""

class DosageUnitName(Enum):
    """Dosage unit of the drug."""

    mg: str
    g: str
    ml: str
    def as_toml(self) -> str:
        """Return the dosage unit as a string for toml serialization."""

class TimeInterval(Enum):
    """Time interval of the drug."""

    day: str
    week: str
    month: str
    def as_toml(self) -> str:
        """Return the time interval as a string for toml serialization."""

class Concentration:
    """Concentration of the drug."""

    unit: DosageUnitName | None
    amount: TimeInterval | None
    def as_toml(self) -> str:
        """Return the concentration as a string for toml serialization."""

@dataclass
class Dosage:
    """Dosage of the drug."""

    concentration: Concentration
    amount: int
    def as_toml(self) -> str:
        """Return the dosage as a string for toml serialization."""

@dataclass
class Drug:
    """Drug details."""

    name: str | None
    dosage: Dosage | str | None
    producer: str | None
    def __post_init__(self) -> None: ...
    def as_toml(self) -> tomlkit.items.InlineTable:
        """Return the drug as a string for toml serialization."""

@dataclass
class Region:
    """Region of the patient."""

    region_name: str
    @staticmethod
    def get_region(region: country.Country) -> Region | None:
        """Return the region from country name."""
    @staticmethod
    def from_country_code(country_code: country.CountryCode) -> Region | None:
        """Return the region from a country code."""
    def as_toml(self) -> str:
        """Return the region as a string for toml serialization."""
