"""Definitions of medical data structures for the patient module."""

from dataclasses import dataclass
from datetime import date
from enum import Enum
from typing import Any, NewType, Optional

import aenum
import tomlkit
import tomlkit.items

from . import country, resource, util


@dataclass
class BloodPressure(util.AsDict):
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
        """Convert a dict of toml data to AntiplateletTherapy."""
        return AntiplateletTherapy(**table)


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
        """Convert a dict of toml data to Diuretics."""
        return Diuretics(
            table["loop_diuretics"],
            util.Drug.from_toml(table["torasemide"]),
            util.Drug.from_toml(table["furosemide"]),
            util.Drug.from_toml(table["thiazide_diuretics"]),
        )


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


class _Sex(Enum):
    """Handles the patient's sex."""

    Male = "Male"
    Female = "Female"
    Other = "Other"

    def as_toml(self) -> str:
        """Return the sex as a string for toml serialization."""
        return self.value


class Sex(Enum):
    """Handles the patient's sex."""

    Male = "Male"
    Female = "Female"
    Other = "Other"

    def as_toml(self) -> str:
        """Return the sex as a string for toml serialization."""
        return self.value


Height = NewType("Height", int)  # in cm
Weight = NewType("Weight", int)  # in kg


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
        table.add("treatment_in_hospital", self.treatment_in_hospital)
        table.add("nyha_stage", self.nyha_stage.value)
        return table

    @staticmethod
    def from_toml(table: dict[str, Any]) -> "HeartInsufficiency":
        """Convert a dict of toml data to HeartInsufficiency."""
        treatment_in_hospital_value = (
            None if table["treatment_in_hospital"] == "Unknown" else table["treatment_in_hospital"]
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
            ("Unknown" if self.treatment_in_hospital is None else str(self.treatment_in_hospital)),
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
            import logging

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
            import logging

            logging.warning(f"Error parsing EmbolicVascularOcclusion: {e}, value was: {table}")
            return EmbolicVascularOcclusion(None, None)

    def as_value_list(self) -> list[str]:
        """Return the embolic vascular occlusion as a list of values."""
        return [
            ("Unknown" if self.peripheral is None else str(self.peripheral)),
            ("Unknown" if self.cerebro_vascular is None else str(self.cerebro_vascular)),
        ]


class SmokingStatus(Enum):
    """Smoking status of the patient."""

    Never = "Never"
    Former = "Former"  # > 6 months
    Current = "Current"

    def as_toml(self) -> str:
        """Return the smoking status as a string for toml serialization."""
        return self.value


@dataclass
class Dob(date, util.AsSimpleTableData):
    """Date of Birth of the patient."""

    date_of_birth: date

    def __new__(cls, date_of_birth: date) -> "Dob":
        """Override date creation to allow for custom initialization."""
        return super().__new__(cls, date_of_birth.year, date_of_birth.month, date_of_birth.day)

    def as_toml(self) -> str:
        """Return the date of birth as a string for toml serialization."""
        return self.date_of_birth.isoformat()

    def as_simple_table_data(self) -> date:
        return self.date_of_birth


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


rm = resource.ResourceManager.instance()
with rm:
    with open("resources/data/ethnicities.txt", "r", encoding="utf-8") as f:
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
