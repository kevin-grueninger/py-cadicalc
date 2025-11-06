from .. import country as country, util as util
from .medical_data import AntiplateletTherapy as AntiplateletTherapy, BloodPressure as BloodPressure, Cholesterol as Cholesterol, Diuretics as Diuretics, Dob as Dob, EmbolicVascularOcclusion as EmbolicVascularOcclusion, Ethnicity as Ethnicity, HeartInsufficiency as HeartInsufficiency, Height as Height, Sex as Sex, SmokingStatus as SmokingStatus, Statins as Statins, Weight as Weight
from dataclasses import dataclass
from datetime import date
from typing import Any

@dataclass
class Parameters:
    """Class for handling parameters from a CSV file.

    The Attributes are the parameters that are used to calculate the risk of a patient.
    These get validated post initialization.
    """
    dob: Dob
    sex: Sex
    region: country.Region
    height: Height
    weight: Weight
    bmi: int
    ethnicity: Ethnicity | None
    smoking_status: SmokingStatus
    arterial_hypertension: bool | None
    blood_pressure: BloodPressure
    diabetes_mellitus: bool | None
    alcohol_consumption: bool | None
    time_since_first_event: int
    coronary_heart_disease: bool | None
    myokardial_infarction: bool | None
    heart_insufficiency: HeartInsufficiency | None
    lvef: int
    atrial_fibrillation: bool | None
    pavk: bool | None
    embolic_vascular_occlusion: EmbolicVascularOcclusion | None
    stroke: bool | None
    tia: bool | None
    cerebral_hemorrhage: bool | None
    aortic_plaques: bool | None
    abdominal_aortic_aneurysm: bool | None
    pulmonary_embolism: bool | None
    previous_bleeding: bool | None
    chronic_kidney_insufficiency: bool | None
    chronic_lung_disease: bool | None
    chronic_liver_disease: bool | None
    cardiac_device_implantation: bool | None
    antiplatelet_therapy: AntiplateletTherapy
    ace_inhibitor: util.Drug
    angiotensin_receptor_blocker: util.Drug
    mineralocorticoid_receptor_antagonist: util.Drug
    sacubitril_valsartan: util.Drug
    sglt_inhibitor: util.Drug
    beta_blocker: util.Drug
    diuretics: Diuretics
    calcium_channel_blocker: util.Drug
    statins: Statins | None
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
    cholesterol: Cholesterol
    hemoglobin: int
    def as_string(self) -> str:
        """Return the parameters as a string for Toml Serialization."""
    @staticmethod
    def from_toml(toml_data: dict[str, Any]) -> Parameters:
        """Create a Parameters instance from a TOML dictionary.

        Args:
            toml_data: The TOML data to parse into a Parameters object

        Returns:
            A Parameters instance

        Raises:
            ValueError: If there is an error parsing the TOML data
        """
    def as_toml(self) -> dict[str, util.TomlType]:
        """Return the parameters as a TOML dictionary."""
    def as_value_dict(self) -> dict[str, Any]:
        """Return the parameters as a dictionary of values."""
    def from_address(self, address: str) -> Any:
        """Get parameter by dot delimited address."""
ParameterValue = int | float | str | date | bool
