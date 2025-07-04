from PySide6.QtCore import QObject

from .. import resource as resource
from .. import util as util
from ..patient import Parameters as Parameters
from ..patient import Patient as Patient
from .convert import dict_to_data as dict_to_data
from .core import Bridge as Bridge
from .models import PatientDataModel as PatientDataModel

class CreatePatientBridge(Bridge, QObject):
    """The bridge for creating a new patient."""
    def create_patient(self, data: dict) -> None:
        """Create a new patient from the form data and set it as the active patient.

        Args:
            data: A dictionary containing the patient data fields
        """
    def get_patient_fields(self) -> list:
        """Get the field names of the patient attributes."""
    def get_medical_fields(self) -> list:
        """Get the field names of the parameter attributes."""
    def get_field_type_info(self, field_name: str) -> dict:
        """Get the type information for a specific field without initializing values.

        Args:
            field_name: The name of the field (with k_ prefix)

        Returns:
            A dictionary containing the properly formatted type information for the field
        """

class ValidatorBridge(Bridge, QObject):
    """The bridge for validating text input based on data type."""
    def validate(self, input_text: str, data_type: str) -> bool:
        """Validate the input text based on the data type."""
