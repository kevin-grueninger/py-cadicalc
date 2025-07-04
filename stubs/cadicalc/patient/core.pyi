from dataclasses import dataclass

import tomlkit.toml_document

from .. import util as util
from .parameters import Parameters as Parameters
from .parameters import ParameterValue as ParameterValue

@dataclass
class Patient:
    """Class for storing a patient's medical data."""

    name: str
    parameters: Parameters
    def age(self) -> int:
        """Calculate the age of the patient."""
    def age_years(self) -> float:
        """Calculate the age of the patient in years with decimal places."""
    def to_toml(self) -> tomlkit.toml_document.TOMLDocument:
        """Convert patient data to a TOML document."""
    def save(self, file_path: str) -> None:
        """Save patient data to a file."""
    def as_value_dict(self) -> dict[str, str]:
        """Return the patient as a dictionary of values."""
    def as_dict(self) -> dict:
        """Return the patient as a dictionary for the table view."""
    @staticmethod
    def from_toml(toml_data: dict) -> Patient:
        """Return a Patient instance from TOML data.

        Args:
            toml_data: The TOML data to convert to a Patient.

        Returns:
            A Patient instance.

        Raises:
            ValueError: If the TOML data is invalid.
        """
    @staticmethod
    def default_patient(name: str = "New Patient") -> Patient:
        """Create a Patient instance with default values.

        Args:
            name: The name of the patient.

        Returns:
            A Patient instance with default values.
        """
    def get_smart_reach_params(self) -> dict:
        """Return the parameters needed to calculate the SMART-REACH score.

        Returns:
            A dictionary of parameters.
        """
    def get_bcn_bio_params(self) -> dict:
        """Return the parameters needed to calculate the BCN Bio score.

        Returns:
            A dictionary of parameters.
        """
    def get_smart_params(self) -> dict:
        """Return the parameters needed to calculate the SMART score.

        Returns:
            A dictionary of parameters.
        """
    def get_chads_vasc_params(self) -> dict:
        """Return the parameters needed to calculate the CHA₂DS₂-VASc score.

        Returns:
            A dictionary of parameters.
        """
    def translate_parameter(self, parameter: str) -> int | float | str | bool:
        """For the given single parameter, return the fitting parameter data.

        Args:
            parameter: The parameter to translate.

        Returns:
            The parameter value.

        Raises:
            ValueError: If the parameter is not found.
        """
    def as_toml(self) -> tomlkit.toml_document.TOMLDocument:
        """Convert patient data to a TOML document (alias for to_toml).

        Returns:
            A TOML document.
        """
