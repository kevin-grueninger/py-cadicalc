"""Module for importing data from files and parsing."""

import logging
from enum import Enum
from os import PathLike
from typing import Self

import tomlkit as toml
from tomlkit.items import Array, Item, Table

import cadicalc.config as config
import cadicalc.patient as patient


def to_toml_item(value) -> Table | Item | Array | str:  # noqa: ANN001
    """Convert a value to a toml item."""
    if isinstance(value, (int, float, str)):
        return toml.item(value)
    if isinstance(value, bool):
        return toml.boolean(value)
    if isinstance(value, list):
        return toml.array(value)
    if hasattr(value, "as_toml"):
        return value.as_toml()
    if isinstance(value, Enum):
        return toml.string(value.value)


# TODO implement Table data format
class XslxData:
    """Class for handling data from an XSLX file."""

    @staticmethod
    def import_xslx(filename: PathLike[str]) -> Self | None:
        """Import data from an XSLX file."""


def import_patient_data(filename: PathLike[str]) -> patient.Patient | None:
    """Import patient data from a file.

    Delegates to the appropriate import function based on the file extension
    or type.
    """


def save_patient_data(patient: patient.Patient, config: config.Config) -> OSError | None:
    """Save the patiend data to a toml file."""
    try:
        with open(config.data_file, "r+", encoding="utf-8") as file:
            file.seek(0)
            file.write(str(patient))
    except OSError as error:
        logging.error("Error saving patient data: %s", error)
        return error
