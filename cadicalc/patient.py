"""Module for the Patient class and associated Data."""

import math
from dataclasses import dataclass
from datetime import date
from enum import Enum

import tomlkit
import tomlkit.items
import tomlkit.toml_document

from . import medical_data
from .parameters import Parameters, ParameterValue, util


# TODO allow the table to display more complex data
def _to_value_dict(values: dict) -> dict[str, str]:
    """Convert a dictionary to a dictionary of ParameterValues."""
    parameter_list = {}

    for key, value in values.items():
        _process_value(key, value, parameter_list)
    return parameter_list


def _process_value(key: str, value: ParameterValue | dict | list, parameter_values: dict) -> None:
    """Process a value and add it to the parameter list."""
    match value:  # TODO dont convert to string, but convert to a all types displayable by Qt
        case _ if isinstance(value, ParameterValue):
            parameter_values[key] = str(value)
        case list():
            parameter_values[key] = ", ".join(value)
        case dict():
            _process_dict(key, value, parameter_values)
        case Enum():
            parameter_values[key] = value.value
        case _ if hasattr(value, "as_value_list") and callable(value.as_value_list):  # type: ignore
            parameter_values[key] = ", ".join(value.as_value_list())  # type: ignore
        case _:
            raise ValueError(f"Value {value} not supported.")


def _process_dict(key: str, value: dict, parameter_list: dict) -> None:
    """Process a dictionary and add it to the parameter list."""
    for k, v in value.items():
        _process_value(f"{key}.{k}", v, parameter_list)


@dataclass
class Patient:
    """Data class for storing patient data."""

    parameters: Parameters
    name: str

    def age(self) -> int:
        """Return the age of the patient.

        Returns:
            The age of the patient by subtracting the date of birth from the current date.
        """
        return (date.today() - self.parameters.dob.date_of_birth).days // 365

    def get_smart_reach_params(
        self,
    ) -> dict:
        """Return the parameters neede to calculate the bcn bio score."""
        return {
            "sex": self.parameters.sex,
            "smoking": (self.parameters.smoking_status == medical_data.SmokingStatus.Current),
            "diabetes_mellitus": bool(self.parameters.diabetis_mellitus),
            "systolic_bp": self.parameters.blood_pressure.systolic,
            "cholesterol_total": self.parameters.cholesterol.total,
            "creatinine": self.parameters.creatinine,
            "nyha_stage": 0
            if (nh := self.parameters.heart_insufficiency) is None
            else nh.nyha_stage.value,
            "atrial_fibrillation": bool(self.parameters.atrial_fibrillation),
            "congestive_hf": bool(self.parameters.heart_insufficiency),
            "geograpgic_region": self.parameters.region,
        }

    def get_bcn_bio_params(self) -> dict:
        return {
            "age": self.age(),
            "female": self.parameters.sex == medical_data.Sex.Female,
            "nyha": self.parameters.heart_insufficiency.nyha_stage.value,  # type:ignore
            "lvef": self.parameters.lvef,
            "egfr": self.parameters.egfr,
            "sodium": self.parameters.sodium,
            "hemoglobin": self.parameters.hemoglobin,
            "furosemide/torasemide": self.parameters.diuretics.furosemide.convert_dosage("day"),
            "no. hospitalizations": None,
            "diabetes mellitus": bool(self.parameters.diabetis_mellitus),
            "acei/arb": (dosage := self.parameters.ace_inhibitor.dosage) is not None
            and dosage.amount > 0,
            "beta blocker treatment": (dosage := self.parameters.beta_blocker.dosage) is not None
            and dosage.amount > 0,
            "statin treatment": self.parameters.statins is not None
            and any(
                [
                    self.parameters.statins.atorvastatin,
                    self.parameters.statins.fluvastatin,
                    self.parameters.statins.rosuvastatin,
                    self.parameters.statins.simvastatin,
                ]
            ),
            "mra": False,  # TODO Find out wether we list these somewhere
            "crt": False,  # TODO Find out wether we list these somewhere
            "icd": False,  # TODO Find out wether we list these somewhere
            "sglt2i": (dosage := self.parameters.sglt_inhibitor.dosage) is not None
            and dosage.amount > 0,
            "hf duration": self.parameters.time_since_first_event,
            "ntprobnp": math.log(self.parameters.nt_probnp)
            if self.parameters.nt_probnp > 0
            else None,
            "hs-ctnt": None,
            "st2": self.parameters.st2,
            "arni": (dosage := self.parameters.angiotensin_receptor_blocker.dosage) is not None
            and dosage.amount > 0,
        }

    def get_smart_params(self) -> dict:
        return {
            "age": self.age(),
            "male": self.parameters.sex == medical_data.Sex.Male,
            "smoking": self.parameters.smoking_status == medical_data.SmokingStatus.Current,
            "systolic bp": self.parameters.blood_pressure.systolic,
            "diabetes mellitus": bool(self.parameters.diabetis_mellitus),
            "coronary heart disease": bool(self.parameters.coronary_heart_disease),
            "cerebrovascular disease": bool(
                (evo := self.parameters.embolic_vascular_occlusion) and bool(evo.cerebro_vascular)
            ),
            "peripheral arterial disease": bool(
                (cvd := self.parameters.embolic_vascular_occlusion) and bool(cvd.peripheral)
            ),
            "abdominal aortic aneurysm": bool(self.parameters.abdominal_aortic_aneurysm),
            "hf duration": self.parameters.time_since_first_event,
            "hdl cholesterol": self.parameters.cholesterol.hdl,
            "total cholesterol": self.parameters.cholesterol.total,
            "egfr": self.parameters.egfr,
            "hs-crp": self.parameters.hs_crp,
            "antithrombotic": any(
                self.parameters.antiplatelet_therapy.as_value_list()
            ),  # TODO antiplatelet?
        }

    def get_chads_vasc_params(self) -> dict:
        """Return the parameters needed to calculate the CHA₂DS₂-VASc score."""
        return {
            "congestive_heart_failure": self.parameters.heart_insufficiency is not None,
            "arterial_hypertension": self.parameters.arterial_hypertension,
            "age": self.age(),
            "diabetis_mellitus": self.parameters.diabetis_mellitus,
            "stroke": self.parameters.stroke,
            "vascular_disease": self.parameters.embolic_vascular_occlusion is not None,
            "sex": self.parameters.sex,
        }

    def translate_parameter(self, parameter: str) -> int | float | str | bool:
        """For the given single parameter, return the fitting parameter data.

        Args:
            parameter: The parameter to translate.

        Returns:
            The parameter value.

        Raises:
            ValueError: If the parameter is not found.
        """
        parameter_mapping = {
            **{
                field: getattr(self.parameters, field)
                for field in Parameters.__dataclass_fields__.keys()
            },
            **self.get_chads_vasc_params(),
            **self.get_bcn_bio_params(),
            **self.get_smart_params(),
            **self.get_smart_reach_params(),
            "female": self.parameters.sex == medical_data.Sex.Female,
        }
        translated_key = util.translate_resource_key(parameter, "clinical_data")
        if translated_key not in parameter_mapping:
            raise ValueError(f"Parameter {translated_key} not found in translate_parameter method.")
        param = parameter_mapping[translated_key]
        return param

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
        if isinstance(param, ValueError):
            raise param
        return Patient(parameters=param, name=name)
