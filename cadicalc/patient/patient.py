"""Module for the Patient class and associated Data."""

import logging
from dataclasses import dataclass
from datetime import date
from typing import Literal

import tomlkit
import tomlkit.items
import tomlkit.toml_document

import cadicalc.patient.medical_data as medical_data
import cadicalc.patient.util as util


@dataclass
class Parameters:
    """Class for handling parameters from a CSV file.

    The Attributes are the parameters that are used to calculate the risk of a patient.
    These get validated post initialization.
    """

    dob: medical_data.Dob
    sex: medical_data.Sex
    # The region the patient lives in
    region: util.Region
    ethnicity: util.MaybeUnknown[medical_data.Ethnicity]
    smoking_status: medical_data.SmokingStatus
    arterial_hypertension: util.MaybeUnknown[bool]
    blood_pressure: medical_data.BloodPressure
    diabetis_mellitus: util.MaybeUnknown[bool]
    alcohol_consumption: util.MaybeUnknown[bool]
    # Months since the first cardio-vascular event
    time_since_first_event: int  # months since
    coronary_heart_disease: util.MaybeUnknown[bool]
    myokardial_infarction: util.MaybeUnknown[bool]
    heart_insufficiency: util.MaybeUnknown[medical_data.HeartInsufficiency]
    lvef: int  # in percent
    atrial_fibrillation: util.MaybeUnknown[bool]
    pavk: util.MaybeUnknown[bool]
    embolic_vascular_occlusion: util.MaybeUnknown[medical_data.EmbolicVascularOcclusion]
    # has a stroke occured
    stroke: util.MaybeUnknown[bool]
    tia: util.MaybeUnknown[bool]
    cerebral_hemorrhage: util.MaybeUnknown[bool]
    aortic_plaques: util.MaybeUnknown[bool]
    abdominal_aortic_aneurysm: util.MaybeUnknown[bool]
    pulmonary_embolism: util.MaybeUnknown[bool]
    previous_bleeding: util.MaybeUnknown[bool]  # or tendency to bleed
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
    ezetimibe: int  # in mg/d
    pcsk9_inhibitor: util.Drug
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
    cholesterol: medical_data.Cholesterol
    hemoglobin: int  # g/dL
    # Height in cm
    height: util.RangeValidator[
        medical_data.Height
    ] = util.range_validated_field(  # noqa: RUF009
        0, 300
    )  # type: ignore
    # Weightutil. in kg
    weight: util.RangeValidator[
        medical_data.Weight
    ] = util.range_validated_field(  # noqa: RUF009
        0, 800
    )  # type: ignore
    # Body mass index in kg/m^2
    # calculated from weight and height
    # the lowest range is 10, the highest is 200
    # a value below 10 is considered incompatible with life
    # the highest value recorded is 186, we add a bit of a buffer
    # if someone wants to go for a new record
    bmi: util.RangeValidator[int] = util.range_validated_field(  # noqa: RUF009
        10, 200
    )  # type: ignore

    def __post_init__(self) -> None:
        """Post initialization validation."""
        for _field, value in self.__dict__.items():
            self.apply_validators(_field, value)

            # convert all MaybeUnknown values to MaybeUnknown objects
            util.convert_to_maybe_unknown(self, _field, value)

        # TODO impl convert from basic types to medical_data types
        if isinstance(self.dob, str):
            self.dob = medical_data.Dob(date_of_birth=date.fromisoformat(self.dob))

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

    @staticmethod
    def from_toml(toml_data: dict) -> "Parameters":
        """Return the parameters as a string for Toml Serialization."""
        return Parameters(**toml_data)  # TODO implement from_toml for parameters

    def as_toml(self) -> dict[str, util.TomlType]:
        """Return the parameters as a string for Toml Serialization."""
        doc = tomlkit.toml_document.TOMLDocument()
        for key, value in self.__dict__.items():
            if isinstance(value, util.tomlconvertible):
                doc.add(key, tomlkit.item(value))
            elif hasattr(value, "as_toml") and callable(value.as_toml):
                toml_value = value.as_toml()
                assert isinstance(
                    toml_value, util.tomlconvertible
                ), "Value must be a toml item"
                doc.add(key, tomlkit.item(toml_value))
            else:
                logging.warning(
                    "Value `%s` of field `%s` not supported, trying to add as string",
                    value,
                    key,
                )
                doc.add(key, tomlkit.item(str(value)))

        return dict(doc.items())


ParameterValue = int | float | str | date | bool
_parametervalues = [int, float, str, date, bool]


def _to_value_dict(values: dict) -> dict[str, str]:
    """Convert a dictionary to a dictionary of ParameterValues."""
    parameter_list = {}

    for key, value in values.items():
        _process_value(key, value, parameter_list)
    return parameter_list


def _process_value(
    key: str, value: ParameterValue | dict | list, parameter_values: dict
) -> None:
    """Process a value and add it to the parameter list."""
    if isinstance(value, ParameterValue):
        parameter_values[key] = str(value)
    elif isinstance(value, list):
        parameter_values.update({key: ", ".join(value)})
    elif isinstance(value, dict):
        _process_dict(key, value, parameter_values)
    elif hasattr(value, "as_value_list") and callable(
        callable(getattr(value, "as_value_list"))  # noqa: B009
    ):
        parameter_values.update({key: ", ".join(value.as_value_list())})
    else:
        raise ValueError(f"Value {value} not supported.")


def _process_dict(key: str, value: dict, parameter_list: dict) -> None:
    """Process a dictionary and add it to the parameter list."""
    for k, v in value.items():
        if isinstance(v, ParameterValue):
            k = f"{key}.{k}"
            parameter_list[k] = str(v)
        elif isinstance(v, list):
            parameter_list.update({key: ", ".join(v)})
        elif isinstance(v, dict):
            nested = {f"{key}.{k}": v for k, v in _to_value_dict(v).items()}
            parameter_list.update(nested)
        else:
            raise ValueError(f"Value {v} not supported.")


@dataclass
class Patient:
    """Data class for storing patient data."""

    parameters: Parameters
    name: str
    BetaSelector = Literal[  # NOSONAR # False positive, this is a static type
        "Univariate", "Multivariate w/o Biomarkers", "Multivariate w Biomarkers"
    ]

    def age(self) -> int:
        """Return the age of the patient.

        Returns:
            The age of the patient by subtracting the date of birth from the current date.
        """
        return (date.today() - self.parameters.dob.date_of_birth).days // 365

    def get_beta_values(self, selector: BetaSelector, select_keys: list[str]) -> dict:
        """Return the beta values of the patient.

        Returns:
            A dictionary of beta values.
        """
        raise NotImplementedError

    def as_toml(self) -> tomlkit.TOMLDocument:
        """Return the patient as a string for toml serialization."""
        doc = tomlkit.toml_document.TOMLDocument()
        doc.add("name", tomlkit.string(self.name))

        for key, value in self.parameters.as_toml().items():
            doc.add(key, tomlkit.item(value))

        return doc

    def as_value_dict(self) -> dict[str, str]:
        """Return the patient as a dict."""
        return _to_value_dict(self.parameters.__dict__)

    @staticmethod
    def from_toml(toml_data: dict) -> "Patient":
        """Return the patient as a string for Toml Serialization."""
        name = toml_data.pop("name")
        param = Parameters.from_toml(toml_data)
        return Patient(parameters=param, name=name)
