import cadicalc.patient.util as util
import tomlkit.items
from _typeshed import Incomplete
from dataclasses import dataclass
from datetime import date
from enum import Enum

@dataclass
class BloodPressure:
    """Blood pressure of a patient. in mmHg."""

    systolic: int
    diastolic: int
    def as_toml(self) -> tomlkit.items.Table:
        """Return the blood pressure as a string for toml serialization."""

@dataclass
class AntiplateletTherapy:
    """Antiplatelet Therapy details."""

    aspirin_plus_dual_antiplatelet: str
    aspirin_plus_low_dose_doac: str
    aspirin: str
    marcumar_falithrom: str
    def as_toml(self) -> tomlkit.items.Table:
        """Return the antiplatelet therapy as a string for toml serialization."""

@dataclass
class Diuretics:
    """Diuretics details."""

    loop_diuretics: bool
    torasemide: util.Drug
    furosemide: util.Drug
    thiazide_diuretics: util.Drug
    def __post_init__(self) -> None: ...
    def as_toml(self) -> tomlkit.items.Table:
        """Return the diuretics as a string for toml serialization."""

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

@dataclass
class Cholesterol:
    """Cholesterol details."""

    total: int
    hdl: int
    ldl: int
    def as_toml(self) -> tomlkit.items.Table:
        """Return the cholesterol as a string for toml serialization."""

class _Sex(Enum):
    """Handles the patient's sex."""

    Male: str
    Female: str
    Other: str
    def as_toml(self) -> str:
        """Return the sex as a string for toml serialization."""

class Sex(Enum):
    """Handles the patient's sex."""

    Male: str
    Female: str
    Other: str
    def as_toml(self) -> str:
        """Return the sex as a string for toml serialization."""

Height: Incomplete
Weight: Incomplete

@dataclass
class HeartInsufficiency:
    """Heart Insufficiency details."""
    class NyhaStage(Enum):
        """NYHA Stage of Heart Insufficiency."""

        StageI = ...
        StageII = ...
        StageIII = ...
        StageIV = ...

    first_diagnosis: date
    treatment_in_hospital: util.MaybeUnknown[bool]
    nyha_stage: NyhaStage
    def __post_init__(self) -> None: ...
    def as_toml(self) -> tomlkit.items.Table:
        """Return the heart insufficiency as a string for toml serialization."""

@dataclass
class EmbolicVascularOcclusion:
    """Embolic Vascular Occlusion details."""

    peripheral: util.MaybeUnknown[bool]
    cerebro_vascular: util.MaybeUnknown[bool]
    def __bool__(self) -> bool:
        """Return true if the patient has an embolic vascular occlusion."""
    def __post_init__(self) -> None: ...
    def as_toml(self) -> tomlkit.items.Table:
        """Return the embolic vascular occlusion as a string for toml serialization."""

class SmokingStatus(Enum):
    """Smoking status of the patient."""

    Never: str
    Former: str
    Current: str
    def as_toml(self) -> str:
        """Return the smoking status as a string for toml serialization."""

@dataclass
class Dob(date):
    """Date of Birth of the patient."""

    date_of_birth: date
    def __new__(cls, date_of_birth: date) -> Dob:
        """Override date creation to allow for custom initialization."""
    def __post_init__(self) -> None: ...
    def as_toml(self) -> str:
        """Return the date of birth as a string for toml serialization."""

class Ethnicity(Enum):
    """Ethnicity of the patient.

    Will be filled dynamically from resources/data/ethnicities.txt.
    """
    def as_toml(self) -> str:
        """Append to a toml document."""

rm: Incomplete
ethnicities: Incomplete
