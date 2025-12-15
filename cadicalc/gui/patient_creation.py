"""Patient creation and validation bridges.

This module contains bridges for creating and validating patient data.
"""

import inspect
import logging
from datetime import date
from enum import Enum
from typing import Union, get_args, get_origin

import aenum
from PySide6.QtCore import QObject, Slot

from .. import resource, util
from ..patient import Parameters, Patient
from .convert import dict_to_data
from .core import Bridge
from .models import PatientDataModel


class CreatePatientBridge(Bridge, QObject):
    """The bridge for creating a new patient."""

    @Slot(dict)  # type: ignore
    def create_patient(self, data: dict) -> None:
        """Create a new patient from the form data and set it as the active patient.

        Args:
            data: A dictionary containing the patient data fields
        """
        # pylint: disable=no-member # false positive
        logging.debug("Creating new patient")

        try:
            # Use parameter data sent from the form, or initialize with defaults
            patient_name = "New Patient"

            # Create a Patient with default values
            new_patient = Patient.default_patient()
            params = new_patient.parameters

            # Update parameters with data from the form (if provided)
            for field_name, field_value in data.items():
                # Skip the k_ prefix if present
                field = field_name[2:] if field_name.startswith("k_") else field_name

                # Skip if the field doesn't exist in Parameters
                if field not in Parameters.__dataclass_fields__ and field != "name":
                    logging.warning(f"Skipping unknown field: {field}")
                    continue

                # Handle name field separately
                if field == "name":
                    # Handle both string and dict formats
                    if isinstance(field_value, dict):
                        patient_name = field_value.get("value", "New Patient")
                    else:
                        patient_name = str(field_value)
                    continue

                # Convert value from QML format back to Python type
                try:
                    if field in Parameters.__dataclass_fields__:
                        field_type = Parameters.__dataclass_fields__[field].type
                        converted_value = dict_to_data(field_value, expected_type=field_type)
                        if converted_value is not None:
                            setattr(params, field, converted_value)
                except Exception as e:
                    logging.error(f"Failed to convert field {field}: {e}")
                    # Continue with other fields, don't stop the whole process for one field

            # Update the patient name
            new_patient.name = patient_name
            logging.info(f"Created new patient: {new_patient.name}")

            # Add to the resource manager
            resource.ResourceManager.instance().add_resource(
                "data/patient", resource.Resource(new_patient)
            )

            # Load it in the patient data model
            patient_data_model: object | None = resource.ResourceManager.instance()[
                "data/patientDataModel"
            ]
            if patient_data_model is not None and isinstance(patient_data_model, object):
                if hasattr(patient_data_model, "load_patient"):
                    assert isinstance(patient_data_model, PatientDataModel), (
                        "Expected patient data model to be of type PatientDataModel"
                    )
                    patient_data_model.load_patient(new_patient)
                    logging.info(f"Loaded patient {new_patient.name} in the patient data model")

        except Exception as e:
            logging.error(f"Error creating patient: {e}")
            raise

    @Slot(result="QStringList")  # type: ignore
    def get_patient_fields(self) -> list:
        """Get the field names of the patient attributes."""
        return [
            f"k_{field}"
            for field in Patient.__dataclass_fields__.keys()  # pylint: disable=no-member # false positive
            if field != "parameters"
        ]

    @Slot(result="QStringList")  # type: ignore
    def get_medical_fields(self) -> list:
        """Get the field names of the parameter attributes."""
        parameter_fields = [f"k_{field}" for field in Parameters.__dataclass_fields__.keys()]  # pylint: disable=no-member # false positive

        return parameter_fields

    @Slot(str, result=dict)  # type: ignore
    def get_field_type_info(self, field_name: str) -> dict:
        """Get the type information for a specific field without initializing values.

        Args:
            field_name: The name of the field (with k_ prefix)

        Returns:
            A dictionary containing the properly formatted type information for the field
        """
        try:
            # Strip k_ prefix if present
            field = field_name[2:] if field_name.startswith("k_") else field_name
            logging.debug(f"Getting type info for field: {field}")

            # Get type information directly without creating values
            return self._get_type_info(field)

        except Exception as e:
            logging.error(f"Error in get_field_type_info for {field_name}: {e}")
            return {"value": "", "qt_type": "string"}

    def _get_type_info(self, field: str) -> dict:
        """Get the type information for a field based on its declaration.

        This focuses on returning the correct type structure without pre-filling values.
        """
        # pylint: disable=no-member # false positive
        # First check if it's a patient field
        if field in Patient.__dataclass_fields__ and field != "parameters":
            field_type = Patient.__dataclass_fields__[field].type
            return self._create_type_info_from_field_type(field, field_type)

        # Then check if it's a parameter field
        elif field in Parameters.__dataclass_fields__:
            field_type = Parameters.__dataclass_fields__[field].type
            return self._create_type_info_from_field_type(field, field_type)

        # Fallback for unrecognized fields
        logging.warning(f"Unrecognized field: {field}")
        return {"value": "", "qt_type": "string"}

    def _create_type_info_from_field_type(self, field: str, field_type) -> dict:  # noqa: C901
        """Create appropriate type information structure based on field type.

        This focuses on the structure needed for TableRow to select the correct component,
        without pre-filling with default values.
        """
        # Handle Union/Optional types (e.g., Optional[bool] = Union[bool, None])
        if get_origin(field_type) is Union:
            child_type = util.get_optional_type(field_type)
            if child_type is not None:
                return self._create_type_info_from_field_type(field, child_type)
            # If we can't extract child type, fall through to default handling

        # Handle enum types
        if inspect.isclass(field_type) and issubclass(field_type, (Enum, aenum.Enum)):
            try:
                # First try with standard enum
                variants = [e.value for e in field_type]
                return {
                    "value": variants[0] if variants else "",
                    "variants": variants,
                    "qt_type": "Enum",
                }
            except Exception:
                try:
                    # Fallback for aenum.Enum which may have different attributes
                    if hasattr(field_type, "__members__"):
                        variants = list(field_type.__members__.keys())
                        return {
                            "value": variants[0] if variants else "",
                            "variants": variants,
                            "qt_type": "Enum",
                        }
                except Exception as e:
                    logging.error(f"Failed to get enum values for {field_type}: {e}")
                    return {"value": "", "qt_type": "string"}

        # Handle special known field types
        if (
            field == "dob"
            or field_type is date
            or (hasattr(field_type, "__origin__") and field_type.__origin__ is date)  # type: ignore
        ):
            return {"day": 1, "month": 1, "year": 2000, "qt_type": "date"}

        # Handle complex types with appropriate default structures
        if field == "blood_pressure":
            return {
                "dict": {"systolic": {"value": 120}, "diastolic": {"value": 80}},
                "qt_type": "BloodPressure",
            }

        if field == "cholesterol":
            return {
                "dict": {"hdl": {"value": 0}, "ldl": {"value": 0}, "total": {"value": 0}},
                "qt_type": "Cholesterol",
            }

        if field == "heart_insufficiency":
            return {
                "dict": {"nyha_stage": "I", "treatment_in_hospital": "No", "first_diagnosis": "No"},
                "qt_type": "HeartInsufficiency",
            }

        if field == "embolic_vascular_occlusion":
            return {
                "dict": {
                    "lower_extremity": False,
                    "upper_extremity": False,
                    "gastrointestinal": False,
                    "organ": False,
                    "renal": False,
                    "skin": False,
                },
                "qt_type": "EmbolicVascularOcclusion",
            }

        if field == "diuretics":
            return {
                "dict": {
                    "loop_diuretics": False,
                    "torasemide": {
                        "name": {"value": ""},
                        "dosage": {"value": 0},
                        "producer": {"value": ""},
                    },
                    "furosemide": {
                        "name": {"value": ""},
                        "dosage": {"value": 0},
                        "producer": {"value": ""},
                    },
                    "thiazide_diuretics": {
                        "name": {"value": ""},
                        "dosage": {"value": 0},
                        "producer": {"value": ""},
                    },
                },
                "qt_type": "Diuretics",
            }

        if field == "statins":
            return {
                "dict": {
                    "atorvastatin": False,
                    "fluvastatin": False,
                    "lovastatin": False,
                    "pravastatin": False,
                    "rosuvastatin": False,
                    "simvastatin": False,
                },
                "qt_type": "Statins",
            }

        if field == "antiplatelet_therapy":
            return {
                "dict": {
                    "aspirin_plus_dual_antiplatelet": {"value": ""},
                    "aspirin_plus_low_dose_doac": {"value": ""},
                    "aspirin": {"value": ""},
                    "marcumar_falithrom": {"value": ""},
                },
                "qt_type": "AntiplateletTherapy",
            }

        if field == "drugs":
            return {
                "dict": {"name": {"value": ""}, "dosage": {"value": 0}, "producer": {"value": ""}},
                "qt_type": "Drug",
            }

        # Handle basic types
        if field_type is bool or (
            hasattr(field_type, "__supertype__") and field_type.__supertype__ is bool  # type: ignore
        ):
            return {"value": False, "qt_type": "bool"}
        elif field_type is int or (
            hasattr(field_type, "__supertype__") and field_type.__supertype__ is int  # type: ignore
        ):
            return {"value": 0, "qt_type": "int"}
        elif field_type is float or (
            hasattr(field_type, "__supertype__") and field_type.__supertype__ is float  # type: ignore
        ):
            return {"value": 0.0, "qt_type": "float"}
        elif field_type is str or (
            hasattr(field_type, "__supertype__") and field_type.__supertype__ is str  # type: ignore
        ):
            return {"value": "", "qt_type": "string"}

        # Default case - just return a string type
        return {"value": "", "qt_type": "string"}


class ValidatorBridge(Bridge, QObject):
    """The bridge for validating text input based on data type."""

    @Slot(str, str, result=bool)  # type: ignore
    def validate(self, input_text: str, data_type: str) -> bool:
        """Validate the input text based on the data type."""
        # Iterate over Parameters dataclass's members and call validate function

        if len(input_text) < 3:
            logging.debug("Validation failed: Text is too short.")
            return False

        validator = resource.ResourceManager.instance()["data/validators"].get(data_type)  # type: ignore
        if validator is None:
            # No validator found, skip validation
            return True
        return validator(input_text)
