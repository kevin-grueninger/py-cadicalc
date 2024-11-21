"""Module for the Patient class and associated Data."""

from dataclasses import dataclass
from datetime import date
from enum import Enum
from typing import Literal

import tomlkit
import tomlkit.items
import tomlkit.toml_document

from .parameters import Parameters, ParameterValue
from .util import MaybeUnknown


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
        case MaybeUnknown():
            if value.data is None:
                parameter_values[key] = "Unknown"
            else:
                _process_value(key, value.data, parameter_values)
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
        if isinstance(param, ValueError):
            raise param
        return Patient(parameters=param, name=name)
