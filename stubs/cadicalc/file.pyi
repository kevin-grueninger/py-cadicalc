from cadicalc.config import Config as Config
from cadicalc.patient import Patient as Patient
from os import PathLike
from tomlkit.items import Array, Item, Table
from typing import Self

def to_toml_item(value) -> Table | Item | Array | str:
    """Convert a value to a toml item."""

class XslxData:
    """Class for handling data from an XSLX file."""
    @staticmethod
    def import_xslx(filename: PathLike[str]) -> Self | None:
        """Import data from an XSLX file."""

def import_patient_data(filename: PathLike[str]) -> Patient | None:
    """Import patient data from a file.

    Delegates to the appropriate import function based on the file extension
    or type.
    """
def save_patient_data(patient: Patient, config: Config) -> OSError | None:
    """Save the patiend data to a toml file."""
