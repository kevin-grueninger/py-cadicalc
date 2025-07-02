"""Core Patient class and related functionality.

This module contains the Patient core class that centralizes patient data handling.
"""

import math
from dataclasses import dataclass
from datetime import date
from enum import Enum

import tomlkit
import tomlkit.items
import tomlkit.toml_document

from .. import util
from .parameters import Parameters, ParameterValue


def _to_value_dict(values: dict) -> dict[str, str]:
    """Convert a dictionary to a dictionary of ParameterValues."""
    parameter_list = {}

    for key, value in values.items():
        # If the value is a list or tuple
        if isinstance(value, (list, tuple)):
            parameter_list[key] = ParameterValue(";".join([str(x) for x in value]))  # type:ignore # Constructors are in fact callable # pylint: disable=not-callable
        # If the value is a dictionary
        elif isinstance(value, dict):
            parameter_list[key] = ParameterValue(str(value))  # type:ignore # Constructors are in fact callable # pylint: disable=not-callable
        # If the value is an AsDict
        elif hasattr(value, "as_dict") and callable(value.as_dict):
            parameter_list[key] = ParameterValue(str(value.as_dict()))  # type:ignore # Constructors are in fact callable # pylint: disable=not-callable
        # If the value is an enum
        elif isinstance(value, Enum):
            parameter_list[key] = ParameterValue(value.name)  # type:ignore # Constructors are in fact callable # pylint: disable=not-callable
        # Otherwise, convert to string
        else:
            parameter_list[key] = ParameterValue(str(value))  # type:ignore # Constructors are in fact callable # pylint: disable=not-callable

    return parameter_list


@dataclass
class Patient:
    """Class for storing a patient's medical data."""

    name: str
    parameters: Parameters

    def age(self) -> int:
        """Calculate the age of the patient."""
        today = date.today()
        dob = self.parameters.dob
        return today.year - dob.year - ((today.month, today.day) < (dob.month, dob.day))

    def age_years(self) -> float:
        """Calculate the age of the patient in years with decimal places."""
        today = date.today()
        dob = self.parameters.dob
        days_in_year = 365.25  # Account for leap years
        days_lived = (today - dob).days  # type:ignore # this works, because Dob is NewType[date]
        return days_lived / days_in_year

    def to_toml(self) -> tomlkit.toml_document.TOMLDocument:
        """Convert patient data to a TOML document."""
        doc = tomlkit.document()
        doc["name"] = self.name
        doc["parameters"] = self.parameters.as_toml()
        return doc

    def save(self, file_path: str) -> None:
        """Save patient data to a file."""
        with open(file_path, "w", encoding="utf-8") as f:
            f.write(tomlkit.dumps(self.to_toml()))

    def as_value_dict(self) -> dict[str, str]:
        """Return the patient as a dictionary of values."""
        result = {"name": self.name}
        result.update(self.parameters.as_value_dict())
        return result

    def as_dict(self) -> dict:
        """Return the patient as a dictionary for the table view."""
        result = _to_value_dict(self.as_value_dict())
        result["name"] = ParameterValue(self.name)  # type:ignore # Constructors are in fact callable # pylint: disable=not-callable
        result["age"] = ParameterValue(str(self.age()))  # type:ignore # Constructors are in fact callable # pylint: disable=not-callable
        return result

    @staticmethod
    def from_toml(toml_data: dict) -> "Patient":
        """Return a Patient instance from TOML data.

        Args:
            toml_data: The TOML data to convert to a Patient.

        Returns:
            A Patient instance.

        Raises:
            ValueError: If the TOML data is invalid.
        """
        # Make a copy to avoid modifying the original
        data = toml_data.copy()
        name = data.pop("name")
        # Pass only the parameters section to Parameters.from_toml
        param_data = data.get("parameters", data)  # Support both nested and flat formats
        param = Parameters.from_toml(param_data)
        if isinstance(param, ValueError):
            raise param
        return Patient(name=name, parameters=param)

    @staticmethod
    def default_patient(name: str = "New Patient") -> "Patient":
        """Create a Patient instance with default values.

        Args:
            name: The name of the patient.

        Returns:
            A Patient instance with default values.
        """
        from .. import country, util
        from . import parameters
        from .medical_data.basic import BloodPressure, Cholesterol, Height, Weight
        from .medical_data.demographics import Dob, Sex, SmokingStatus
        from .medical_data.medications import AntiplateletTherapy, Diuretics

        today = date.today()
        params = parameters.Parameters(
            dob=Dob(date(today.year - 50, 1, 1)),  # type: ignore # this works, because Dob is NewType[date]
            sex=Sex.Male,
            region=country.Region.Europe,
            height=Height(170),
            weight=Weight(70),
            bmi=24,
            ethnicity=None,
            smoking_status=SmokingStatus.Never,
            arterial_hypertension=None,
            blood_pressure=BloodPressure(systolic=120, diastolic=80),
            diabetis_mellitus=None,
            alcohol_consumption=None,
            time_since_first_event=0,
            coronary_heart_disease=None,
            myokardial_infarction=None,
            heart_insufficiency=None,
            lvef=55,
            atrial_fibrillation=None,
            pavk=None,
            embolic_vascular_occlusion=None,
            stroke=None,
            tia=None,
            cerebral_hemorrhage=None,
            aortic_plaques=None,
            abdominal_aortic_aneurysm=None,
            pulmonary_embolism=None,
            previous_bleeding=None,
            chronic_kidney_insufficiency=None,
            chronic_lung_disease=None,
            chronic_liver_disease=None,
            cardiac_device_implantation=None,
            antiplatelet_therapy=AntiplateletTherapy(
                aspirin_plus_dual_antiplatelet="",
                aspirin_plus_low_dose_doac="",
                aspirin="",
                marcumar_falithrom="",
            ),
            ace_inhibitor=util.Drug(None, None, None),
            angiotensin_receptor_blocker=util.Drug(None, None, None),
            mineralocorticoid_receptor_antagonist=util.Drug(None, None, None),
            sacubitril_valsartan=util.Drug(None, None, None),
            sglt_inhibitor=util.Drug(None, None, None),
            beta_blocker=util.Drug(None, None, None),
            diuretics=Diuretics(
                loop_diuretics=False,
                torasemide=util.Drug(None, None, None),
                furosemide=util.Drug(None, None, None),
                thiazide_diuretics=util.Drug(None, None, None),
            ),
            calcium_channel_blocker=util.Drug(None, None, None),
            statins=None,
            ezetimibe=0,
            pcsk9_inhibitor=util.Drug(None, None, None),
            sodium=140,
            creatinine=80,
            egfr=90,
            cystatin_c=0,
            gdf_15=0,
            total_bilirubin=0,
            alt=0,
            ast=0,
            troponin_t_hs_ctnt=0,
            nt_probnp=0,
            st2=0,
            hs_crp=0,
            cholesterol=Cholesterol(total=0, hdl=0, ldl=0),
            hemoglobin=140,
        )
        return Patient(name=name, parameters=params)

    def get_smart_reach_params(self) -> dict:
        """Return the parameters needed to calculate the SMART-REACH score.

        Returns:
            A dictionary of parameters.
        """
        from .medical_data.demographics import SmokingStatus

        return {
            "sex": self.parameters.sex,
            "smoking": (self.parameters.smoking_status == SmokingStatus.Current),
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
        """Return the parameters needed to calculate the BCN Bio score.

        Returns:
            A dictionary of parameters.
        """
        from .medical_data.demographics import Sex

        return {
            "age": self.age(),
            "female": self.parameters.sex == Sex.Female,
            "nyha": self.parameters.heart_insufficiency.nyha_stage.value
            if self.parameters.heart_insufficiency
            else 0,
            "lvef": self.parameters.lvef,
            "egfr": self.parameters.egfr,
            "sodium": self.parameters.sodium,
            "hemoglobin": self.parameters.hemoglobin,
            "furosemide/torasemide": self.parameters.diuretics.furosemide.convert_dosage("day")
            if hasattr(self.parameters.diuretics.furosemide, "convert_dosage")
            else 0,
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
            "mra": False,  # Mineralocorticoid receptor antagonist status
            "crt": False,  # Cardiac Resynchronization Therapy status
            "icd": False,  # Implantable Cardioverter Defibrillator status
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
        """Return the parameters needed to calculate the SMART score.

        Returns:
            A dictionary of parameters.
        """
        from .medical_data.demographics import Sex, SmokingStatus

        return {
            "age": self.age(),
            "male": self.parameters.sex == Sex.Male,
            "smoking": self.parameters.smoking_status == SmokingStatus.Current,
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
            "antithrombotic": any(self.parameters.antiplatelet_therapy.as_value_list()),
        }

    def get_chads_vasc_params(self) -> dict:
        """Return the parameters needed to calculate the CHA₂DS₂-VASc score.

        Returns:
            A dictionary of parameters.
        """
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
        from .medical_data.demographics import Sex

        parameter_mapping = {
            **{
                field: getattr(self.parameters, field)
                for field in Parameters.__dataclass_fields__.keys()  # pylint: disable=no-member
            },
            **self.get_chads_vasc_params(),
            **self.get_bcn_bio_params(),
            **self.get_smart_params(),
            **self.get_smart_reach_params(),
            "female": self.parameters.sex == Sex.Female,
        }
        translated_key = util.translate_resource_key(parameter, "clinical_data")
        if translated_key not in parameter_mapping:
            raise ValueError(f"Parameter {translated_key} not found in translate_parameter method.")
        param = parameter_mapping[translated_key]
        return param

    # Alias as_toml to to_toml for backward compatibility
    def as_toml(self) -> tomlkit.toml_document.TOMLDocument:
        """Convert patient data to a TOML document (alias for to_toml).

        Returns:
            A TOML document.
        """
        return self.to_toml()
