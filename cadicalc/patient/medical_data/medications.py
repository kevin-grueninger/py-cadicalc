"""Medication-related medical data classes.

This module contains classes for medication-related data such as:
- Antiplatelet therapy
- Diuretics
- Statins
- Ezetimibe
"""

from dataclasses import dataclass
from typing import Any

import tomlkit
import tomlkit.items

from ... import util


@dataclass
class AntiplateletTherapy(util.AsDict):
    """Antiplatelet Therapy details."""

    aspirin_plus_dual_antiplatelet: str
    aspirin_plus_low_dose_doac: str
    aspirin: str
    marcumar_falithrom: str

    def as_toml(self) -> tomlkit.items.Table:
        """Return the antiplatelet therapy as a string for toml serialization."""
        table = tomlkit.table()
        table.add("aspirin_plus_dual_antiplatelet", self.aspirin_plus_dual_antiplatelet)
        table.add("aspirin_plus_low_dose_doac", self.aspirin_plus_low_dose_doac)
        table.add("aspirin", self.aspirin)
        table.add("marcumar_falithrom", self.marcumar_falithrom)
        return table

    def as_value_list(self) -> list[str]:
        """Return the antiplatelet therapy as a list of values."""
        return [
            self.aspirin_plus_dual_antiplatelet,
            self.aspirin_plus_low_dose_doac,
            self.aspirin,
            self.marcumar_falithrom,
        ]

    @staticmethod
    def from_toml(table: dict[str, Any]) -> "AntiplateletTherapy":
        """Convert a dict of toml data to AntiplateletTherapy.

        Args:
            table: Dict containing the AntiplateletTherapy data

        Returns:
            An AntiplateletTherapy instance

        Raises:
            KeyError: If a required field is missing
        """
        try:
            required_fields = [
                "aspirin_plus_dual_antiplatelet",
                "aspirin_plus_low_dose_doac",
                "aspirin",
                "marcumar_falithrom",
            ]

            # Check for missing fields
            missing_fields = [field for field in required_fields if field not in table]
            if missing_fields:
                raise KeyError(
                    f"Missing required fields in AntiplateletTherapy data: {', '.join(missing_fields)}"
                )

            return AntiplateletTherapy(**table)
        except Exception as e:
            # Add context to the error message
            error_msg = f"Error parsing AntiplateletTherapy data: {e!s}"
            raise ValueError(error_msg) from e


@dataclass
class Diuretics(util.AsDict):
    """Diuretics details."""

    loop_diuretics: bool
    torasemide: util.Drug
    furosemide: util.Drug
    thiazide_diuretics: util.Drug

    def __post_init__(self) -> None:
        if self.torasemide == "" or self.torasemide is None:
            self.torasemide = util.Drug(None, None, None)
        if self.furosemide == "" or self.furosemide is None:
            self.furosemide = util.Drug(None, None, None)
        if self.thiazide_diuretics == "" or self.thiazide_diuretics is None:
            self.thiazide_diuretics = util.Drug(None, None, None)

    def as_value_list(self) -> list[str]:
        """Return the diuretics as a list of values."""
        return [
            str(self.loop_diuretics),
            *self.torasemide.as_value_list(),
            *self.furosemide.as_value_list(),
            *self.thiazide_diuretics.as_value_list(),
        ]

    def as_toml(self) -> tomlkit.items.Table:
        """Return the diuretics as a string for toml serialization."""
        table = tomlkit.table()
        table.add("loop_diuretics", value=self.loop_diuretics)
        table.add("torasemide", self.torasemide.as_toml())
        table.add("furosemide", self.furosemide.as_toml())
        table.add("thiazide_diuretics", self.thiazide_diuretics.as_toml())
        return table

    @staticmethod
    def from_toml(table: dict[str, Any]) -> "Diuretics":
        """Convert a dict of toml data to Diuretics.

        Args:
            table: Dict containing the Diuretics data

        Returns:
            A Diuretics instance

        Raises:
            KeyError: If a required field is missing
        """
        try:
            required_fields = ["loop_diuretics", "torasemide", "furosemide", "thiazide_diuretics"]

            # Check for missing fields
            missing_fields = [field for field in required_fields if field not in table]
            if missing_fields:
                error_msg = (
                    f"Missing required fields in Diuretics data: {', '.join(missing_fields)}"
                )
                # Detect if this looks like AntiplateletTherapy data
                if (
                    "aspirin" in table
                    or "aspirin_plus_dual_antiplatelet" in table
                    or "marcumar_falithrom" in table
                ):
                    error_msg += (
                        ". This appears to be AntiplateletTherapy data rather than Diuretics data."
                    )
                raise KeyError(error_msg)

            return Diuretics(
                table["loop_diuretics"],
                util.Drug.from_toml(table["torasemide"]),
                util.Drug.from_toml(table["furosemide"]),
                util.Drug.from_toml(table["thiazide_diuretics"]),
            )
        except Exception as e:
            # Add context to the error message
            error_msg = f"Error parsing Diuretics data: {e!s}"
            raise ValueError(error_msg) from e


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
        table = tomlkit.table()
        table.add("fluvastatin", self.fluvastatin)
        table.add("pravastatin", self.pravastatin)
        table.add("simvastatin", self.simvastatin)
        table.add("atorvastatin", self.atorvastatin)
        table.add("lovastatin", self.lovastatin)
        table.add("rosuvastatin", self.rosuvastatin)
        return table

    @staticmethod
    def from_toml(table: dict[str, Any]) -> "Statins":
        """Convert a dict of toml data to Statins."""
        return Statins(**table)


@dataclass
class Ezetimibe(util.AsDict):
    """Ezetimibe medication details."""

    # Implementation based on the structure in Parameters

    def as_toml(self) -> tomlkit.items.Table:
        """Return the ezetimibe as a string for toml serialization."""
        table = tomlkit.table()
        # Add relevant fields when implemented
        return table

    @staticmethod
    def from_toml(table: dict[str, Any]) -> "Ezetimibe":
        """Convert a dict of toml data to Ezetimibe."""
        return Ezetimibe()  # Update with actual fields when implemented
