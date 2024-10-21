import cadicalc.patient.patient as patient
import cadicalc.patient.util as util
import tomlkit as toml
from os import PathLike
from typing import Literal

def to_toml_item(value: util.TomlConvertibleType) -> util.TomlType:
    """Convert a value to a toml item."""

class XslxData:
    """Class for handling data from an XSLX file."""
    @staticmethod
    def import_xslx(filename: PathLike[str]) -> XslxData | None:
        """Import data from an XSLX file."""

def save_patient_data(patient: patient.Patient, save_path: PathLike[str], file_format: Literal['toml', 'xslx']) -> OSError | None:
    """Save the patiend data to a toml file."""
def import_patient_data(filename: PathLike[str]) -> patient.Patient | OSError | None:
    """Import patient data from a file.

    Delegates to the appropriate import function based on the file extension
    or type.
    """
