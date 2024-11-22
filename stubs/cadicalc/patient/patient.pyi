import cadicalc.patient.medical_data as medical_data
import cadicalc.patient.util as util
from dataclasses import dataclass
from datetime import date

@dataclass
class Parameters:
    """Class for handling parameters from a CSV file.

    The Attributes are the parameters that are used to calculate the risk of a patient.
    These get validated post initialization.
    """

    dob: medical_data.Dob
    sex: medical_data.Sex
    region: util.Region
    ethnicity: util.MaybeUnknown[medical_data.Ethnicity]
    smoking_status: medical_data.SmokingStatus
    arterial_hypertension: util.MaybeUnknown[bool]
    blood_pressure: medical_data.BloodPressure
    diabetis_mellitus: util.MaybeUnknown[bool]
    alcohol_consumption: util.MaybeUnknown[bool]
    time_since_first_event: int
    coronary_heart_disease: util.MaybeUnknown[bool]
    myokardial_infarction: util.MaybeUnknown[bool]
    heart_insufficiency: util.MaybeUnknown[medical_data.HeartInsufficiency]
    lvef: int
    atrial_fibrillation: util.MaybeUnknown[bool]
    pavk: util.MaybeUnknown[bool]
    embolic_vascular_occlusion: util.MaybeUnknown[medical_data.EmbolicVascularOcclusion]
    stroke: util.MaybeUnknown[bool]
    tia: util.MaybeUnknown[bool]
    cerebral_hemorrhage: util.MaybeUnknown[bool]
    aortic_plaques: util.MaybeUnknown[bool]
    abdominal_aortic_aneurysm: util.MaybeUnknown[bool]
    pulmonary_embolism: util.MaybeUnknown[bool]
    previous_bleeding: util.MaybeUnknown[bool]
    chronic_kidney_insufficiency: util.MaybeUnknown[bool]
    chronic_lung_disease: util.MaybeUnknown[bool]
    chronic_liver_disease: util.MaybeUnknown[bool]
    cardiac_device_implantation: util.MaybeUnknown[bool]
    antiplatelet_therapy: medical_data.AntiplateletTherapy
    ace_inhibitor: util.Drug
    angiotensin_receptor_blocker: util.Drug
    mineralocorticoid_receptor_antagonist: util.Drug
    sacubitril_valsartan: util.Drug
    sglt_inhibitor: util.Drug
    beta_blocker: util.Drug
    diuretics: medical_data.Diuretics
    calcium_channel_blocker: util.Drug
    statins: medical_data.Statins | None
    ezetimibe: int
    pcsk9_inhibitor: util.Drug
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
    cholesterol: medical_data.Cholesterol
    hemoglobin: int
    height: util.RangeValidator[medical_data.Height] = ...
    weight: util.RangeValidator[medical_data.Weight] = ...
    bmi: util.RangeValidator[int] = ...
    def __post_init__(self) -> None:
        """Post initialization validation."""
    def apply_validators(self, _field, value) -> None: ...
    def as_string(self) -> str:
        """Return the parameters as a string for Toml Serialization."""
    @staticmethod
    def from_toml(toml_data: dict) -> Parameters:
        """Return the parameters as a string for Toml Serialization."""

ParameterValue = int | float | str | date | bool

@dataclass
class Patient:
    """Data class for storing patient data."""

    parameters: Parameters
    name: str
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
    def as_toml(self) -> util.TomlType:
        """Return the patient as a string for toml serialization."""
    def as_value_dict(self) -> dict[str, str]:
        """Return the patient as a dict."""
    @staticmethod
    def from_toml(toml_data: dict) -> Patient:
        """Return the patient as a string for Toml Serialization."""
