"""Medical conditions data classes.

This module contains classes for medical conditions such as:
- Heart Insufficiency
- Embolic Vascular Occlusion
"""

import logging
from dataclasses import dataclass
from datetime import date
from enum import Enum
from typing import Any, Optional

import tomlkit
import tomlkit.items

from ... import util


@dataclass
class HeartInsufficiency(util.AsDict):
    """Heart Insufficiency details."""

    class NyhaStage(Enum):
        """NYHA Stage of Heart Insufficiency."""

        StageI = 1
        StageII = 2
        StageIII = 3
        StageIV = 4

    first_diagnosis: date
    # in the last 12 months
    treatment_in_hospital: Optional[bool]
    nyha_stage: NyhaStage

    def as_toml(self) -> tomlkit.items.Table:
        """Return the heart insufficiency as a string for toml serialization."""
        table = tomlkit.table()
        table.add("first_diagnosis", self.first_diagnosis.isoformat())
        table.add(
            "treatment_in_hospital",
            util.serialize_tri_state_bool(self.treatment_in_hospital),
        )
        table.add("nyha_stage", self.nyha_stage.value)
        return table

    @staticmethod
    def from_toml(table: dict[str, Any]) -> "HeartInsufficiency":
        """Convert a dict of toml data to HeartInsufficiency."""
        raw_treatment = table.get("treatment_in_hospital")
        treatment_in_hospital_value = (
            None
            if util.is_none_token(raw_treatment)
            else util.coerce_tri_state_bool(raw_treatment)
        )
        _date = (
            date.fromisoformat(table["first_diagnosis"])
            if isinstance(table["first_diagnosis"], str)
            else table["first_diagnosis"]
        )
        return HeartInsufficiency(
            _date,
            treatment_in_hospital_value,
            HeartInsufficiency.NyhaStage(table["nyha_stage"]),
        )

    def as_value_list(self) -> list[str]:
        """Return the heart insufficiency as a list of values."""
        return [
            self.first_diagnosis.isoformat(),
            util.serialize_tri_state_bool(self.treatment_in_hospital),
            str(self.nyha_stage.value),
        ]


@dataclass
class EmbolicVascularOcclusion(util.AsDict):
    """Embolic Vascular Occlusion details."""

    peripheral: Optional[bool]
    cerebro_vascular: Optional[bool]

    def __bool__(self) -> bool:
        """Return true if the patient has an embolic vascular occlusion."""
        return bool(self.peripheral) or bool(self.cerebro_vascular)

    def as_toml(self) -> tomlkit.items.Table:
        """Return the embolic vascular occlusion as a string for toml serialization."""
        table = tomlkit.table()
        table.add("peripheral", self.peripheral)
        table.add("cerebro_vascular", self.cerebro_vascular)
        return table

    @staticmethod
    def from_toml(table: dict[str, Any] | str | None) -> "EmbolicVascularOcclusion":
        """Convert a dict of toml data to EmbolicVascularOcclusion.

        Args:
            table: The value to convert to EmbolicVascularOcclusion. Can be a dictionary
                  with peripheral and cerebro_vascular keys, a string, or None.

        Returns:
            An EmbolicVascularOcclusion instance
        """
        # Handle None value
        if table is None:
            return EmbolicVascularOcclusion(None, None)

        # Handle string input
        if isinstance(table, str):
            if table.lower() in ["unknown", "none", "", "false", "null"]:
                return EmbolicVascularOcclusion(None, None)
            elif table.lower() == "true":
                # If it's just a boolean string, assume both are True
                return EmbolicVascularOcclusion(True, True)
            # Try to parse JSON-like string
            elif table.startswith("{") and table.endswith("}"):
                try:
                    import json

                    parsed = json.loads(table.replace("'", '"'))
                    return EmbolicVascularOcclusion(
                        peripheral=parsed.get("peripheral"),
                        cerebro_vascular=parsed.get("cerebro_vascular"),
                    )
                except Exception:
                    pass
            # If it's another string, log it but return defaults
            logging.warning(f"Unknown string value for EmbolicVascularOcclusion: {table}")
            return EmbolicVascularOcclusion(None, None)

        # Handle dict input
        try:
            # Handle dict with "value" key (common QML format)
            if "value" in table and isinstance(table["value"], (dict, bool, str)):
                if isinstance(table["value"], dict):
                    peripheral_value = table["value"].get("peripheral")
                    cerebro_value = table["value"].get("cerebro_vascular")
                    return EmbolicVascularOcclusion(peripheral_value, cerebro_value)
                elif isinstance(table["value"], bool):
                    # If it's a boolean, apply to both fields
                    return EmbolicVascularOcclusion(table["value"], table["value"])
                elif isinstance(table["value"], str) and table["value"].lower() in [
                    "true",
                    "yes",
                    "1",
                ]:
                    return EmbolicVascularOcclusion(True, True)
                elif isinstance(table["value"], str) and table["value"].lower() in [
                    "false",
                    "no",
                    "0",
                ]:
                    return EmbolicVascularOcclusion(False, False)

            # Handle standard dict format
            peripheral_value = (
                None if table.get("peripheral") in ["Unknown", None] else table.get("peripheral")
            )
            cerebro_vascular_value = (
                None
                if table.get("cerebro_vascular") in ["Unknown", None]
                else table.get("cerebro_vascular")
            )

            # Convert string boolean values to actual booleans
            if isinstance(peripheral_value, str):
                if peripheral_value.lower() in ["true", "yes", "1"]:
                    peripheral_value = True
                elif peripheral_value.lower() in ["false", "no", "0"]:
                    peripheral_value = False

            if isinstance(cerebro_vascular_value, str):
                if cerebro_vascular_value.lower() in ["true", "yes", "1"]:
                    cerebro_vascular_value = True
                elif cerebro_vascular_value.lower() in ["false", "no", "0"]:
                    cerebro_vascular_value = False

            return EmbolicVascularOcclusion(
                peripheral_value,
                cerebro_vascular_value,
            )
        except (AttributeError, TypeError) as e:
            # Handle case where table doesn't have get method or other error
            logging.warning(f"Error parsing EmbolicVascularOcclusion: {e}, value was: {table}")
            return EmbolicVascularOcclusion(None, None)

    def as_value_list(self) -> list[str]:
        """Return the embolic vascular occlusion as a list of values."""
        return [
            ("Unknown" if self.peripheral is None else str(self.peripheral)),
            ("Unknown" if self.cerebro_vascular is None else str(self.cerebro_vascular)),
        ]
