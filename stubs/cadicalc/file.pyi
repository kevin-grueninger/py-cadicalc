import cadicalc.patient
import cadicalc.patient.patient as patient
import cadicalc.patient.util as util
import tomlkit as toml
from _typeshed import Incomplete
from dataclasses import dataclass
from datetime import datetime
from enum import Enum
from os import PathLike
from pathlib import Path
from typing import Literal

def to_toml_item(value: util.TomlConvertibleType) -> util.TomlType:
    """Convert a value to a toml item."""

class XslxData:
    """Class for handling data from an XSLX file."""
    @staticmethod
    def import_xslx(filename: PathLike[str]) -> XslxData | None:
        """Import data from an XSLX file."""

def save_patient_data(
    patient: patient.Patient, save_path: PathLike[str], file_format: Literal["toml", "xslx"]
) -> OSError | None:
    """Save the patiend data to a toml file."""

def import_patient_data(filename: PathLike[str]) -> patient.Patient | OSError | None:
    """Import patient data from a file.

    Delegates to the appropriate import function based on the file extension
    or type.
    """

ChangeUri: Incomplete
ZIP_PATH_ALLOWD_CHARS: str

@dataclass
class ZipPath(str):
    """Path to a file in a zip archive."""

    path: str
    def __new__(cls, path: str) -> ZipPath:
        """Create a new instance of ZipPath."""
    def __post_init__(self) -> None: ...

class ChangePath:
    """Exact location of a change in a save file.

    has format `path/to/file.ext:line_from:column_from::line_to:column_to`.
    """

    path: str
    entire_file: bool
    def __init__(self, path: ChangeUri | Path) -> None: ...
    def file(self) -> Path:
        """Get the file path of the change."""
    def range(self) -> tuple[int, int, int, int] | None:
        """Get the range of the change."""

class ChangeType(Enum):
    """Type of change."""

    ADD: str
    REMOVE: str
    UPDATE: str

@dataclass
class Change:
    """Change history entry."""

    date: datetime
    type: ChangeType
    path: ChangePath | None

@dataclass
class Diff:
    """Data difference between two versions."""

    date: datetime
    changes: list[Change]
    data: dict[str, util.TomlType]

@dataclass
class MetaData:
    """Meta data for a save file."""

    version: str
    last_updated: datetime
    creation_date: datetime
    change_history: list[Diff] | None

@dataclass
class SaveFile:
    """Class for handling save files."""

    save_path: Path
    meta_data: MetaData
    config_files: list[ZipPath]
    patient_data: cadicalc.patient.patient.Patient
    resource_files: dict[str, ZipPath]
    data_diff: list[Diff]
    is_loaded: bool = ...
    def __init__(self, save_path: PathLike[str]) -> None:
        """Initialize the save file."""
    def save(self) -> OSError | None:
        """Save the save file."""
    def load(self) -> OSError | None:
        """Load the save file."""
    def close(self) -> None:
        """Close the save file, clearing all data."""
    def add_diff(self, diff: Diff) -> None:
        """Add a diff to the save file."""
    def get_diff(
        self, date: datetime | None, name: str | None, change: Change | None
    ) -> Diff | None:
        """Get a diff from the save file."""
