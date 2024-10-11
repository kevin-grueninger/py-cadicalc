"""Module for the Patient class and associated Data."""

from dataclasses import dataclass
from datetime import date
from typing import Literal

from cadicalc.patient.medical_data import (
    AntiplateletTherapy,
    BloodPressure,
    Cholesterol,
    Diuretics,
    Dob,
    EmbolicVascularOcclusion,
    Ethnicity,
    HeartInsufficiency,
    Height,
    Sex,
    SmokingStatus,
    Statins,
    Weight,
)
from cadicalc.patient.util import (
    Drug,
    MaybeUnknown,
    RangeValidator,
    Region,
    convert_to_maybe_unknown,
    range_validated_field,
)


@dataclass
class Parameters:
    """Class for handling parameters from a CSV file.

    The Attributes are the parameters that are used to calculate the risk of a patient.
    These get validated post initialization.
    """

    dob: Dob
    sex: Sex
    # The region the patient lives in
    region: Region
    ethnicity: MaybeUnknown[Ethnicity]
    smoking_status: SmokingStatus
    arterial_hypertension: MaybeUnknown[bool]
    blood_pressure: BloodPressure
    diabetis_mellitus: MaybeUnknown[bool]
    alcohol_consumption: MaybeUnknown[bool]
    # Months since the first cardio-vascular event
    time_since_first_event: int  # months since
    coronary_heart_disease: MaybeUnknown[bool]
    myokardial_infarction: MaybeUnknown[bool]
    heart_insufficiency: MaybeUnknown[HeartInsufficiency]
    lvef: int  # in percent
    atrial_fibrillation: MaybeUnknown[bool]
    pavk: MaybeUnknown[bool]
    embolic_vascular_occlusion: MaybeUnknown[EmbolicVascularOcclusion]
    # has a stroke occured
    stroke: MaybeUnknown[bool]
    tia: MaybeUnknown[bool]
    cerebral_hemorrhage: MaybeUnknown[bool]
    aortic_plaques: MaybeUnknown[bool]
    abdominal_aortic_aneurysm: MaybeUnknown[bool]
    pulmonary_embolism: MaybeUnknown[bool]
    previous_bleeding: MaybeUnknown[bool]  # or tendency to bleed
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
    ezetimibe: int  # in mg/d
    pcsk9_inhibitor: Drug
    sodium: int  # in mmol/l
    creatinine: int  # in µmol/L, mg/dl
    egfr: int  # mL/min/1,73m2
    cystatin_c: int  #  (replacement for GDF-15), [mg/L]
    gdf_15: int  # ng/L
    total_bilirubin: int  # mg/dL
    alt: int  # U/L
    ast: int  # U/L
    troponin_t_hs_ctnt: int  # pg/mL
    nt_probnp: int  # ng/L
    st2: int  # ng/mL
    hs_crp: int  # mg/dL
    cholesterol: Cholesterol
    hemoglobin: int  # g/dL
    # Height in cm
    height: RangeValidator[Height] = range_validated_field(  # noqa: RUF009
        0, 300
    )  # only for sanity check
    # Weight in kg
    weight: RangeValidator[Weight] = range_validated_field(  # noqa: RUF009
        0, 800
    )  # only for sanity check
    # Body mass index in kg/m^2
    # calculated from weight and height
    # the lowest range is 10, the highest is 200
    # a value below 10 is considered incompatible with life
    # the highest value recorded is 186, we add a bit of a buffer
    # if someone wants to go for a new record
    bmi: RangeValidator[int] = range_validated_field(10, 200)  # noqa: RUF009

    def __post_init__(self) -> None:
        """Post initialization validation."""
        for _field, value in self.__dict__.items():
            self.apply_validators(_field, value)

            # convert all MaybeUnknown values to MaybeUnknown objects
            convert_to_maybe_unknown(self, _field, value)

    def apply_validators(self, _field, value) -> None:  # type: ignore  # noqa: ANN001, D102
        if (  # we need to do this the hacky way
            # pylint: disable=no-member
            validator := self.__dataclass_fields__[_field].metadata.get("validator")
        ) is not None:
            validator.validate(value)
            self.__dict__[_field] = value

    def __str__(self) -> str:
        return "\n".join(
            # pylint: disable=no-member
            [f"{key} = {value}" for key, value in self.__dataclass_fields__.items()]
        )

    def as_string(self) -> str:
        """Return the parameters as a string for Toml Serialization."""
        return str(self)


@dataclass
class Patient:
    """Data class for storing patient data."""

    parameters: Parameters

    BetaSelector = Literal["Univariate", "Multivariate w/o Biomarkers", "Multivariate w Biomarkers"]

    def age(self) -> int:
        """Return the age of the patient.

        Returns:
            The age of the patient by subtracting the date of birth from the current date.
        """
        return date.today() - self.parameters.dob

    def get_beta_values(self, selector: BetaSelector, select_keys: list[str]) -> dict:
        """Return the beta values of the patient.

        Returns:
            A dictionary of beta values.
        """
        raise NotImplementedError
