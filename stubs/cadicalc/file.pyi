from _typeshed import Incomplete
from cadicalc.patient import Patient as Patient
from dataclasses import dataclass
from datetime import datetime
from os import PathLike
from typing import NamedTuple, Self

class HeartInsufficiency(NamedTuple):
    first_diagnosis: Incomplete
    last_treatment_in_hospital: Incomplete
    nyha_stage: Incomplete

class BloodPressure(NamedTuple):
    systolic: Incomplete
    diastolic: Incomplete

class EmbolicVascularOcclusion(NamedTuple):
    peripheral: Incomplete
    cerebro_vascular: Incomplete

class AntiplateletTherapy(NamedTuple):
    aspirin_plus_dual_antiplatelet: Incomplete
    aspirin_plus_low_dose_doac: Incomplete
    aspirin: Incomplete
    marcumar_falithrom: Incomplete

class Diuretics(NamedTuple):
    loop_diuretics: Incomplete
    torasemide: Incomplete
    furosemide: Incomplete
    thiazide_diuretics: Incomplete

class Statins(NamedTuple):
    fluvastatin: Incomplete
    pravastatin: Incomplete
    simvastatin: Incomplete
    atorvastatin: Incomplete
    lovastatin: Incomplete
    rosuvastatin: Incomplete

class Cholesterol(NamedTuple):
    total: Incomplete
    hdl: Incomplete
    ldl: Incomplete

@dataclass
class Parameters:
    """Class for handling parameters from a CSV file."""
    age: int
    sex: str
    height: float
    weight: float
    bmi: int
    ethnicity: str
    smoking_status: str
    arterial_hypertonia: str
    blood_pressure: BloodPressure
    diabetis_mellitus: bool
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
