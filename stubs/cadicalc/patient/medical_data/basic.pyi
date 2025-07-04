from dataclasses import dataclass
from typing import Any

import tomlkit.items
from _typeshed import Incomplete

from ... import util as util
from ... import validators as validators

@dataclass
class BloodPressure(util.AsDict, util.Validate):
    """Blood pressure of a patient. in mmHg."""

    systolic: int
    diastolic: int
    def as_toml(self) -> tomlkit.items.Table:
        """Return the blood pressure as a string for toml serialization."""
    def as_value_list(self) -> list[str]:
        """Return the blood pressure as a list of values."""
    @staticmethod
    def from_toml(table: dict[str, Any]) -> BloodPressure:
        """Convert a dict of toml data to BloodPressure."""
    def is_valid(self) -> bool: ...

@dataclass
class Cholesterol(util.AsDict):
    """Cholesterol details."""

    total: int
    hdl: int
    ldl: int
    def as_toml(self) -> tomlkit.items.Table:
        """Return the cholesterol as a string for toml serialization."""
    @staticmethod
    def from_toml(table: dict[str, Any]) -> Cholesterol:
        """Convert a dict of toml data to Cholesterol."""
    def as_value_list(self) -> list[str]:
        """Return the cholesterol as a list of values."""

Height: Incomplete
Weight: Incomplete
