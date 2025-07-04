from dataclasses import dataclass
from typing import Any

import tomlkit.items

from ... import util as util

@dataclass
class AntiplateletTherapy(util.AsDict):
    """Antiplatelet Therapy details."""

    aspirin_plus_dual_antiplatelet: str
    aspirin_plus_low_dose_doac: str
    aspirin: str
    marcumar_falithrom: str
    def as_toml(self) -> tomlkit.items.Table:
        """Return the antiplatelet therapy as a string for toml serialization."""
    def as_value_list(self) -> list[str]:
        """Return the antiplatelet therapy as a list of values."""
    @staticmethod
    def from_toml(table: dict[str, Any]) -> AntiplateletTherapy:
        """Convert a dict of toml data to AntiplateletTherapy.

        Args:
            table: Dict containing the AntiplateletTherapy data

        Returns:
            An AntiplateletTherapy instance

        Raises:
            KeyError: If a required field is missing
        """

@dataclass
class Diuretics(util.AsDict):
    """Diuretics details."""

    loop_diuretics: bool
    torasemide: util.Drug
    furosemide: util.Drug
    thiazide_diuretics: util.Drug
    def __post_init__(self) -> None: ...
    def as_value_list(self) -> list[str]:
        """Return the diuretics as a list of values."""
    def as_toml(self) -> tomlkit.items.Table:
        """Return the diuretics as a string for toml serialization."""
    @staticmethod
    def from_toml(table: dict[str, Any]) -> Diuretics:
        """Convert a dict of toml data to Diuretics.

        Args:
            table: Dict containing the Diuretics data

        Returns:
            A Diuretics instance

        Raises:
            KeyError: If a required field is missing
        """

@dataclass
class Statins(util.AsDict):
    """Statins details."""

    fluvastatin: bool
    pravastatin: bool
    simvastatin: bool
    atorvastatin: bool
    lovastatin: bool
    rosuvastatin: bool
    def as_toml(self) -> tomlkit.items.Table:
        """Return the statins as a string for toml serialization."""
    @staticmethod
    def from_toml(table: dict[str, Any]) -> Statins:
        """Convert a dict of toml data to Statins."""

@dataclass
class Ezetimibe(util.AsDict):
    """Ezetimibe medication details."""
    def as_toml(self) -> tomlkit.items.Table:
        """Return the ezetimibe as a string for toml serialization."""
    @staticmethod
    def from_toml(table: dict[str, Any]) -> Ezetimibe:
        """Convert a dict of toml data to Ezetimibe."""
