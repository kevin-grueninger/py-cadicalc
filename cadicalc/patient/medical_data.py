"""Definitions of medical data structures for the patient module."""

from dataclasses import dataclass
from datetime import date
from enum import Enum

import tomlkit

from cadicalc.patient.util import Drug, MaybeUnknown, check_all_maybe_unknown


@dataclass
class BloodPressure:
    """Blood pressure of a patient. in mmHg."""

    systolic: int
    diastolic: int

    def as_toml(self) -> tomlkit.items.Table:
        """Return the blood pressure as a string for toml serialization."""
        table = tomlkit.table()
        table.add("systolic", self.systolic)
        table.add("diastolic", self.diastolic)
        return table


@dataclass
class AntiplateletTherapy:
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


@dataclass
class Diuretics:
    """Diuretics details."""

    loop_diuretics: bool
    torasemide: Drug
    furosemide: Drug
    thiazide_diuretics: Drug

    def __post_init__(self) -> None:
        if self.torasemide == "" or self.torasemide is None:
            self.torasemide = Drug(None, None, None)
        if self.furosemide == "" or self.furosemide is None:
            self.furosemide = Drug(None, None, None)
        if self.thiazide_diuretics == "" or self.thiazide_diuretics is None:
            self.thiazide_diuretics = Drug(None, None, None)

    def as_toml(self) -> tomlkit.items.Table:
        """Return the diuretics as a string for toml serialization."""
        table = tomlkit.table()
        table.add("loop_diuretics", value=self.loop_diuretics)
        table.add("torasemide", self.torasemide.as_toml())
        table.add("furosemide", self.furosemide.as_toml())
        table.add("thiazide_diuretics", self.thiazide_diuretics.as_toml())
        return table


@dataclass
class Statins:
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


@dataclass
class Cholesterol:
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


class _Sex(Enum):
    """Handles the patient's sex."""

    Male = "Male"
    Female = "Female"
    Other = "Other"

    def as_toml(self) -> str:
        """Return the sex as a string for toml serialization."""
        return self.value


Sex = Enum(
    "Sex",
    {"Male": _Sex.Male, "Female": _Sex.Female, "Other": _Sex.Other},
)
Sex.as_toml = _Sex.as_toml


Height = int  # in cm
Weight = int  # in kg


@dataclass
class HeartInsufficiency:
    """Heart Insufficiency details."""

    class NyhaStage(Enum):
        """NYHA Stage of Heart Insufficiency."""

        StageI = 1
        StageII = 2
        StageIII = 3
        StageIV = 4

    first_diagnosis: date
    # in the last 12 months
    treatment_in_hospital: MaybeUnknown[bool]
    nyha_stage: NyhaStage

    def __post_init__(self) -> None:
        check_all_maybe_unknown(self)

    def as_toml(self) -> tomlkit.items.Table:
        """Return the heart insufficiency as a string for toml serialization."""
        table = tomlkit.table()
        table.add("first_diagnosis", self.first_diagnosis.isoformat())
        table.add("treatment_in_hospital", self.treatment_in_hospital.as_toml())
        table.add("nyha_stage", self.nyha_stage.value)
        return table


@dataclass
class EmbolicVascularOcclusion:
    """Embolic Vascular Occlusion details."""

    peripheral: MaybeUnknown[bool]
    cerebro_vascular: MaybeUnknown[bool]

    def __bool__(self) -> bool:
        """Return true if the patient has an embolic vascular occlusion."""
        return bool(self.peripheral) or bool(self.cerebro_vascular)

    def __post_init__(self) -> None:
        check_all_maybe_unknown(self)

    def as_toml(self) -> tomlkit.items.Table:
        """Return the embolic vascular occlusion as a string for toml serialization."""
        table = tomlkit.table()
        table.add("peripheral", self.peripheral.as_toml())
        table.add("cerebro_vascular", self.cerebro_vascular.as_toml())
        return table


class SmokingStatus(Enum):
    """Smoking status of the patient."""

    Never = "Never"
    Former = "Former"  # > 6 months
    Current = "Current"

    def as_toml(self) -> str:
        """Return the smoking status as a string for toml serialization."""
        return self.value


@dataclass
class Dob:
    """Date of Birth of the patient."""

    dob: date

    def __post_init__(self) -> None:
        check_all_maybe_unknown(self)

    def as_toml(self) -> str:
        """Return the date of birth as a string for toml serialization."""
        return self.dob.isoformat()


class _Ethnicity(Enum):
    """Ethnicity of the patient.

    Will be filled dynamically from resources/data/ethnicities.txt.
    """

    def as_toml(self) -> str:
        """Append to a toml document."""
        return self.value


class Ethnicity: ...  # noqa: D101


with open("resources/data/ethnicities.txt", "r", encoding="utf-8") as f:
    import cadicalc.resource as resource

    rm = resource.ResourceManager.instance()
    ethnicities = f.read().splitlines()
    rm.add_resource("data/ethniciites", ethnicities)

    # also add region and subregion names to the Ethnicity enum
    ethnicities.extend(rm.get_resource("region_names"))
    ethnicities.extend([y for x in rm.get_resource("subregion_names").values() for y in x])

    Ethnicity = Enum("Ethnicity", {e: e for e in ethnicities})
    Ethnicity.as_toml = _Ethnicity.as_toml
