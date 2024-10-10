import cadicalc.country as country
from _typeshed import Incomplete
from cadicalc.config import Config as Config
from cadicalc.patient import Patient as Patient
from dataclasses import dataclass
from datetime import datetime
from enum import Enum
from os import PathLike
from tomlkit import TOMLDocument
from typing import Literal, Self, TypeVar
from typing_extensions import Generic

class TomlWriter:
    """Baseclass for writing data to a toml document object."""
    title: Incomplete
    toml_data: Incomplete
    def __init__(self, title: str) -> None: ...
    def write_toml(self, document: TOMLDocument) -> None:
        """Write the data to a toml document."""

@dataclass
class HeartInsufficiency(TomlWriter):
    """Heart Insufficiency details."""
    first_diagnosis: str
    last_treatment_in_hospital: str
    nyha_stage: int
    def __post_init__(self) -> None: ...

@dataclass
class BloodPressure(TomlWriter):
    """Blood pressure of a patient. in mmHg."""
    systolic: float
    diastolic: float
    def __post_init__(self) -> None: ...

@dataclass
class EmbolicVascularOcclusion(TomlWriter):
    """Embolic Vascular Occlusion details."""
    peripheral: str
    cerebro_vascular: str
    def __post_init__(self) -> None: ...

@dataclass
class AntiplateletTherapy(TomlWriter):
    """Antiplatelet Therapy details."""
    aspirin_plus_dual_antiplatelet: str
    aspirin_plus_low_dose_doac: str
    aspirin: str
    marcumar_falithrom: str
    def __post_init__(self) -> None: ...

@dataclass
class Diuretics(TomlWriter):
    """Diuretics details."""
    loop_diuretics: str
    torasemide: str
    furosemide: str
    thiazide_diuretics: str
    def __post_init__(self) -> None: ...

@dataclass
class Statins(TomlWriter):
    """Statins details."""
    fluvastatin: str
    pravastatin: str
    simvastatin: str
    atorvastatin: str
    lovastatin: str
    rosuvastatin: str
    def __post_init__(self) -> None: ...

@dataclass
class Cholesterol(TomlWriter):
    """Cholesterol details."""
    total: float
    hdl: float
    ldl: float
    def __post_init__(self) -> None: ...
T = TypeVar('T')

class Validator(Generic[T]):
    """Base class for validating data."""
    @staticmethod
    def validate(data: T) -> bool:
        """Validate the data."""

class RangeValidator(Generic[T], Validator[T]):
    """Validates data within a range."""
    min_value: Incomplete
    max_value: Incomplete
    only_warning: Incomplete
    def __init__(self, min_value: T, max_value: T, only_warning: bool = False) -> None: ...
    def validate(self, value: T) -> ValueError | None:
        """Validate the data."""

def range_validated_field(min_value: T, max_value: T, only_warning: bool = False) -> T:
    """Return a field with a range validator."""
def validated_field(type: T, validator: Validator[T]) -> None:
    """Return a field with a custom validator."""

class Sex(TomlWriter):
    """Handles the patient's sex."""
    class _Sex(Enum):
        Male: str
        Female: str
        Other: str
    sex: Incomplete
    def __init__(self, value: Literal['Male', 'Female', 'Other']) -> None: ...
    def as_string(self) -> str:
        """Convert to string representation for toml serialization."""
Height = int
Weight = int

class Region(TomlWriter):
    """Region of the patient."""
    region: Incomplete
    def __init__(self, region: str) -> None: ...
    @staticmethod
    def get_region(region: country.CountryName) -> Self | None:
        """Return the region from country name."""
    @staticmethod
    def from_country_code(country_code: country.CountryCode) -> Self | None:
        """Return the region from a country code."""

class SmokingStatus(Enum):
    """Smoking status of the patient."""
    Never: str
    Former: str
    Current: str
    def as_string(self) -> str:
        """Convert to string representation for toml serialization."""

@dataclass
class MaybeUnknown(Generic[T]):
    """Holds data that might be unknown.

    This is to signal that a None value is not equivalent to a `No` value.
    """
    data: T | None
    def as_string(self) -> str:
        """Convert to string representation for toml serialization."""

@dataclass
class Parameters:
    """Class for handling parameters from a CSV file.

    The Attributes are the parameters that are used to calculate the risk of a patient.
    These get validated post initialization.
    """
    sex: Sex
    region: Region
    smoking_status: SmokingStatus
    arterial_hypertonia: MaybeUnknown[bool]
    blood_pressure: BloodPressure
    diabetis_mellitus: MaybeUnknown[bool]
    alcohol_consumption: bool
    time_since_first_event: float
    coronal_heart_disease: bool
    myokardial_infarction: bool
    heart_insufficiency: HeartInsufficiency
    lvef: int
    atrial_fibrillation: bool
    pavk: bool
    embolic_vascular_occlusion: EmbolicVascularOcclusion
    stroke: bool
    tia: datetime
    cerebral_hemorrhage: bool
    aortic_plaques: bool
    abdominal_aortic_aneurysm: bool
    pulmonary_embolism: bool
    stattgehabter_blutungen: bool
    chronische_niereninsuffizienz: bool
    chronische_lungenerkrankung: bool
    chronische_leberinsuffizienz: bool
    kardiale_deviceimplantation: bool
    antiplatelet_therapy: AntiplateletTherapy
    ace_inhibitor: bool
    angiotensin_receptor_blocker: bool
    mineralocorticoid_receptor_antagonist: bool
    sacubitril_valsartan: bool
    sglt_inhibitor: bool
    beta_blocker: bool
    diuretics: Diuretics
    calcium_channel_blocker: bool
    statins: Statins
    ezetimibe: bool
    pcsk9_inhibitor: bool
    sodium: float
    creatinine: float
    egfr: float
    cystatin_c: float
    gdf_15: float
    total_bilirubin: float
    alt: float
    ast: float
    troponin_t_hs_ctnt: float
    nt_probnp: float
    st2: float
    hs_crp: float
    cholesterol: Cholesterol
    hemoglobin: float
    age: RangeValidator[int] = ...
    height: RangeValidator[Height] = ...
    weight: RangeValidator[Weight] = ...
    bmi: RangeValidator[int] = ...
    def __post_init__(self) -> None:
        """Post initialization validation."""
    def as_string(self) -> str:
        """Return the parameters as a string for Toml Serialization."""

class XslxData:
    """Class for handling data from an XSLX file."""
    @staticmethod
    def import_xslx(filename: PathLike[str]) -> Self | None:
        """Import data from an XSLX file."""

def import_patient_data(filename: PathLike[str]) -> Patient | None:
    """Import patient data from a file.

    Delegates to the appropriate import function based on the file extension
    or type.
    """
def save_patient_data(patient: Patient, config: Config) -> OSError | None:
    """Save the patiend data to a toml file."""
