"""Demographics-related medical data classes.

This module contains classes for demographic information such as:
- Sex
- Ethnicity
- Smoking Status
- Date of Birth
"""

import os
from dataclasses import dataclass
from datetime import date as datetime_date  # Import with an alias
from enum import Enum
from typing import NewType, Union  # Ensure Union is imported

import aenum

from ... import country, resource, util


@dataclass
class Date(util.AsDict):  # Assuming util.AsDict is appropriate
    """Date of an event."""

    year: int
    month: int
    day: int

    def as_toml(self) -> str:
        """Return the date as a TOML-compatible string."""
        return f"{self.year:04d}-{self.month:02d}-{self.day:02d}"

    @staticmethod
    def from_string(date_string: str) -> "Date":
        """Convert a string in YYYY-MM-DD format to a Date object."""
        try:
            parts = list(map(int, date_string.split("-")))
            if len(parts) == 3:
                # TODO: Add validation for year, month, day ranges (e.g., month 1-12)
                return Date(parts[0], parts[1], parts[2])
            raise ValueError("Date string must be in YYYY-MM-DD format.")
        except Exception as e:
            err_msg = f"Invalid date string format or content: '{date_string}'. Error: {e!s}"
            raise ValueError(err_msg) from e

    @staticmethod
    def from_toml(value: Union[str, datetime_date]) -> "Date":
        """Convert a TOML string or datetime.date object to a Date object."""
        if isinstance(value, str):
            return Date.from_string(value)
        if isinstance(value, datetime_date):
            return Date(value.year, value.month, value.day)
        err_msg = (
            f"Cannot convert type {type(value).__name__} with value '{value!r}' to Date object."
        )
        raise TypeError(err_msg)

    def __str__(self) -> str:
        return self.as_toml()


Dob = NewType("Dob", Date)


class Sex(Enum):
    """Sex of a patient."""

    Male = "Male"
    Female = "Female"
    Other = "Other"

    def as_toml(self) -> str:
        """Return the sex as a string for toml serialization."""
        return self.value

    @staticmethod
    def from_toml(value: str) -> "Sex":
        """Convert a string to Sex."""
        return Sex(value)


class SmokingStatus(Enum):
    """Smoking status of a patient."""

    Never = "Never"
    Former = "Former"  # > 6 months
    Current = "Current"

    def as_toml(self) -> str:
        """Return the smoking status as a string for toml serialization."""
        return self.value

    @staticmethod
    def from_toml(value: str) -> "SmokingStatus":
        """Convert a string to SmokingStatus."""
        return SmokingStatus(value)


class Ethnicity(aenum.Enum):  # type: ignore
    """Ethnicity of the patient.

    Will be filled dynamically from resources/data/ethnicities.txt.
    """

    @staticmethod
    def from_toml(value: str) -> "Ethnicity":
        """Create an instance of the enum from a toml string."""
        if value not in Ethnicity._value2member_map_:
            raise ValueError(f"Invalid value: {value}")
        return Ethnicity._value2member_map_[value]

    def as_toml(self) -> str:
        """Append to a toml document."""
        return self.value


# Initialize Ethnicity enum with values from the resources
rm = resource.ResourceManager.instance()
with rm:
    ethnicities_path = os.path.join("resources", "data", "ethnicities.txt")
    with open(ethnicities_path, "r", encoding="utf-8") as f:
        ethnicities = f.read().splitlines()
        rm.add_resource("data/ethnicities", resource.Resource(ethnicities))

        # also add region and subregion names to the Ethnicity enum
        ethnicities.extend(util.flatten_list(country.regions()))
        ethnicities.extend(util.flatten_list(country.subregions()))
        ethnicities.extend(util.flatten_list(country.subregions()))
        # also add the countries and regions adjectives as ethnicities
        adjectives = rm["adjectives"]
        if adjectives is None or not isinstance(adjectives, dict):
            raise ValueError("Adjectives not found in resources")
        ethnicities.extend(adjectives.values())
        ethnicities = set(ethnicities)
        for n in ethnicities:
            aenum.extend_enum(Ethnicity, n, n)
