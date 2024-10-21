"""Module for importing data from files and parsing."""

import logging
from os import PathLike
from pathlib import Path
from typing import Literal

import tomlkit as toml

import cadicalc.patient.patient as patient
import cadicalc.patient.util as util


def to_toml_item(value: util.TomlConvertibleType) -> util.TomlType:
    """Convert a value to a toml item."""
    if isinstance(value, util.TomlConvertibleType):
        return toml.item(value)


# TODO implement Table data format
class XslxData:
    """Class for handling data from an XSLX file."""

    @staticmethod
    def import_xslx(filename: PathLike[str]) -> "XslxData | None":
        """Import data from an XSLX file."""


def save_patient_data(
    patient: patient.Patient,
    save_path: PathLike[str],
    file_format: Literal["toml", "xslx"],
) -> OSError | None:
    """Save the patiend data to a toml file."""
    logging.info("Saving patient data to `%s`.", save_path)

    if file_format == "toml":
        with open(save_path, "w") as file:
            doc = toml.document()
            doc.append(None, patient.as_toml())
            file.write(doc.as_string())
    elif file_format == "xslx":
        logging.error("XSLX file format not supported yet.")
        raise NotImplementedError(
            "XSLX file format not supported yet."
        )  # TODO implement XSLX saving
    else:
        logging.error("Unsupported file format `%s`.", file_format)
        return OSError(f"Unsupported file format `{file_format}`.")


def import_patient_data(filename: PathLike[str]) -> patient.Patient | OSError | None:
    """Import patient data from a file.

    Delegates to the appropriate import function based on the file extension
    or type.
    """
    logging.info("Loading patient data from `%s`.", filename)
    path = Path(filename)
    if not (path.exists() and path.is_file()):
        logging.error("File `%s` not found.", filename)
        return None

    try:
        match path.suffix:
            case ".toml":
                with open(filename, "r") as file:
                    doc = toml.parse(file.read())
                    return patient.Patient.from_toml(doc)
            case ".xslx":
                logging.error("XSLX file format not supported yet.")
                raise NotImplementedError(
                    "XSLX file format not supported yet."
                )  # TODO implement XSLX loading
            case _:
                logging.error("Unsupported file format `%s`.", path.suffix)
                return None
    except OSError as e:
        logging.error("Error reading file `%s`.", filename)
        return e
    except Exception as _e:
        logging.error("Error parsing file `%s`.", filename)
        # TODO: add more specific error handling
