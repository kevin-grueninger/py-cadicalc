import cadicalc.country as country
import cadicalc.resource as resource
import tomlkit
from _typeshed import Incomplete
from dataclasses import dataclass
from datetime import date
from enum import Enum
from typing import Any, Generic, Self, TypeVar

T = TypeVar("T")

@dataclass
class MaybeUnknown(Generic[T]):
    """Holds data that might be unknown.

    This is to signal that a None value is not equivalent to a `No` value.
    """

    data: T | None
    def as_toml(self) -> Any:
        """Return the data as a string for toml serialization."""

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

def dataclass_field_name(obj, _field: str) -> str:
    """Return the name of the field in the dataclass."""

def dataclass_field_type_generic(obj, _field: str):
    """Return the type of the field in the dataclass generics."""

def convert_to_maybe_unknown(obj, _field: str, value) -> None:
    """Convert a field to a MaybeUnknown object if it was defined as such."""

def check_all_maybe_unknown(obj) -> None:
    """Check and set all fields to MaybeUnknown if they were defined as such."""

class DosageUnitName(Enum):
    """Dosage unit of the drug."""

    mg: str
    g: str
    ml: str
    def as_toml(self) -> str:
        """Return the dosage unit as a string for toml serialization."""

class TimeInterval(Enum):
    """Time interval of the drug."""

    day: str
    week: str
    month: str
    def as_toml(self) -> str:
        """Return the time interval as a string for toml serialization."""

class Concentration:
    """Concentration of the drug."""

    unit: DosageUnitName
    amount: TimeInterval
    def as_toml(self) -> str:
        """Return the concentration as a string for toml serialization."""

@dataclass
class Dosage:
    """Dosage of the drug."""

    concentration: Concentration
    amount: int
    def as_toml(self) -> str:
        """Return the dosage as a string for toml serialization."""

@dataclass
class Drug:
    """Drug details."""

    name: str
    dosage: Dosage
    producer: str | None
    def __post_init__(self) -> None: ...
    def as_toml(self) -> tomlkit.items.InlineTable:
        """Return the drug as a string for toml serialization."""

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
    torasemide: Drug
    furosemide: Drug
    thiazide_diuretics: Drug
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

Sex: Incomplete
Height = int
Weight = int

@dataclass
class Region:
    """Region of the patient."""

    region: str
    @staticmethod
    def get_region(region: country.Country) -> Self | None:
        """Return the region from country name."""
    @staticmethod
    def from_country_code(country_code: country.CountryCode) -> Self | None:
        """Return the region from a country code."""
    def as_toml(self) -> str:
        """Return the region as a string for toml serialization."""

class SmokingStatus(Enum):
    """Smoking status of the patient."""

    Never: str
    Former: str
    Current: str
    def as_toml(self) -> str:
        """Return the smoking status as a string for toml serialization."""

@dataclass
class Dob:
    """Date of Birth of the patient."""

    dob: date
    def __post_init__(self) -> None: ...
    def as_toml(self) -> str:
        """Return the date of birth as a string for toml serialization."""

class _Ethnicity(Enum):
    """Ethnicity of the patient.

    Will be filled dynamically from resources/data/ethnicities.txt.
    """
    def as_toml(self) -> str:
        """Append to a toml document."""

class Ethnicity: ...

rm: Incomplete
ethnicities: Incomplete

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
    treatment_in_hospital: MaybeUnknown[bool]
    nyha_stage: NyhaStage
    def __post_init__(self) -> None: ...
    def as_toml(self) -> tomlkit.items.Table:
        """Return the heart insufficiency as a string for toml serialization."""

@dataclass
class EmbolicVascularOcclusion:
    """Embolic Vascular Occlusion details."""

    peripheral: MaybeUnknown[bool]
    cerebro_vascular: MaybeUnknown[bool]
    def __bool__(self) -> bool:
        """Return true if the patient has an embolic vascular occlusion."""
    def __post_init__(self) -> None: ...
    def as_toml(self) -> tomlkit.items.Table:
        """Return the embolic vascular occlusion as a string for toml serialization."""

@dataclass
class Parameters:
    """Class for handling parameters from a CSV file.

    The Attributes are the parameters that are used to calculate the risk of a patient.
    These get validated post initialization.
    """

    dob: Dob
    sex: Sex
    region: Region
    ethnicity: MaybeUnknown[Ethnicity]
    smoking_status: SmokingStatus
    arterial_hypertension: MaybeUnknown[bool]
    blood_pressure: BloodPressure
    diabetis_mellitus: MaybeUnknown[bool]
    alcohol_consumption: MaybeUnknown[bool]
    time_since_first_event: int
    coronary_heart_disease: MaybeUnknown[bool]
    myokardial_infarction: MaybeUnknown[bool]
    heart_insufficiency: MaybeUnknown[HeartInsufficiency]
    lvef: int
    atrial_fibrillation: MaybeUnknown[bool]
    pavk: MaybeUnknown[bool]
    embolic_vascular_occlusion: MaybeUnknown[EmbolicVascularOcclusion]
    stroke: MaybeUnknown[bool]
    tia: MaybeUnknown[bool]
    cerebral_hemorrhage: MaybeUnknown[bool]
    aortic_plaques: MaybeUnknown[bool]
    abdominal_aortic_aneurysm: MaybeUnknown[bool]
    pulmonary_embolism: MaybeUnknown[bool]
    previous_bleeding: MaybeUnknown[bool]
    chronic_kidney_insufficiency: MaybeUnknown[bool]
    chronic_lung_disease: MaybeUnknown[bool]
    chronic_liver_disease: MaybeUnknown[bool]
    cardiac_device_implantation: MaybeUnknown[bool]
    antiplatelet_therapy: AntiplateletTherapy
    ace_inhibitor: Drug
    angiotensin_receptor_blocker: Drug
    mineralocorticoid_receptor_antagonist: Drug
    sacubitril_valsartan: Drug
    sglt_inhibitor: Drug
    beta_blocker: Drug
    diuretics: Diuretics
    calcium_channel_blocker: Drug
    statins: Statins | None
    ezetimibe: int
    pcsk9_inhibitor: Drug
    sodium: int
    creatinine: int
    egfr: int
    cystatin_c: int
    gdf_15: int
    total_bilirubin: int
    alt: int
    ast: int
    troponin_t_hs_ctnt: int
    nt_probnp: int
    st2: int
    hs_crp: int
    cholesterol: Cholesterol
    hemoglobin: int
    height: RangeValidator[Height] = ...
    weight: RangeValidator[Weight] = ...
    bmi: RangeValidator[int] = ...
    def __post_init__(self) -> None:
        """Post initialization validation."""
    def apply_validators(self, _field, value) -> None: ...
    def as_string(self) -> str:
        """Return the parameters as a string for Toml Serialization."""

@dataclass
class RiskData(resource.ResourceType):
    """Data class for storing risk data."""
    @staticmethod
    def from_dict(data: dict) -> RiskData:
        """Create a RiskData object from a dictionary of data."""
    @staticmethod
    def load(data: dict) -> resource.ResourceType | resource.ResourceManagerError | Exception:
        """Load the given data into a RiskData object and add it to the resource manager.

        Parameters:
        - data (dict): The data to be loaded into a RiskData object.

        Returns:
        - RiskData | ResourceManagerError: The loaded RiskData object if successful
            , otherwise a ResourceManagerError.

        Raises:
        - ResourceManagerError: If there is an error with the resource manager.
        - Exception: If there is an error loading the data.

        """

@dataclass
class Patient:
    """Data class for storing patient data."""

    risk_data: RiskData
    parameters: Parameters
    BetaSelector = ...
    def age(self) -> int:
        """Return the age of the patient.

        Returns:
            The age of the patient by subtracting the date of birth from the current date.
        """
    def get_beta_values(self, selector: BetaSelector, select_keys: list[str]) -> dict:
        """Return the beta values of the patient.

        Returns:
            A dictionary of beta values.
        """
