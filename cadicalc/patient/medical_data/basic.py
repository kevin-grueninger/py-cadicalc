"""Basic medical data classes.

This module contains classes for basic medical measurements such as:
- Blood pressure
- Cholesterol
- Height
- Weight
"""

from dataclasses import dataclass
from typing import Any, NewType

import tomlkit
import tomlkit.items

from ... import util, validators


@dataclass
class BloodPressure(util.AsDict, util.Validate):
    """Blood pressure of a patient. in mmHg."""

    systolic: int
    diastolic: int

    def as_toml(self) -> tomlkit.items.Table:
        """Return the blood pressure as a string for toml serialization."""
        table = tomlkit.table()
        table.add("systolic", self.systolic)
        table.add("diastolic", self.diastolic)
        return table

    def as_value_list(self) -> list[str]:
        """Return the blood pressure as a list of values."""
        return [str(self.systolic), str(self.diastolic)]

    @staticmethod
    def from_toml(table: dict[str, Any]) -> "BloodPressure":
        """Convert a dict of toml data to BloodPressure."""
        return BloodPressure(**table)

    def is_valid(self) -> bool:
        return validators.validate_field("systolic", self.systolic) and validators.validate_field(
            "diastolic", self.diastolic
        )


@dataclass
class Cholesterol(util.AsDict):
    """Cholesterol details."""

    total: int  # in mg/mL
    hdl: int  # in mg/mL
    ldl: int  # in mg/mL

    def as_toml(self) -> tomlkit.items.Table:
        """Return the cholesterol as a string for toml serialization."""
        table = tomlkit.table()
        table.add("total", self.total)
        table.add("hdl", self.hdl)
        table.add("ldl", self.ldl)
        return table

    @staticmethod
    def from_toml(table: dict[str, Any]) -> "Cholesterol":
        """Convert a dict of toml data to Cholesterol."""
        return Cholesterol(**table)

    def as_value_list(self) -> list[str]:
        """Return the cholesterol as a list of values."""
        return [str(self.total), str(self.hdl), str(self.ldl)]


# Basic measurement types
Height = NewType("Height", int)  # in cm
Weight = NewType("Weight", int)  # in kg
