import threading
from dataclasses import dataclass
from datetime import date, datetime
from enum import Enum
from os import PathLike
from pathlib import Path
from types import NoneType as NoneType
from typing import ValuesView

import tomlkit.items
from _typeshed import Incomplete

from . import config as config
from . import patient as patient
from . import resource as resource
from . import util as util
from .parsers import rules as rules
from .parsers.rules import Boolean as Boolean
from .parsers.rules import Number as Number
from .score.core import score_from_text as score_from_text
from .translate import translate_by_key as translate_by_key
from .validators import register_validator as register_validator

def to_toml_item(value: util.TomlConvertibleType) -> util.TomlType:
    """Convert a value to a toml item."""

class FileFormat(Enum):
    """Supported file formats."""

    TOML: str
    XLSX: str
    @staticmethod
    def from_str(fmt: str) -> FileFormat | ValueError:
        """Return the file format from a string."""

def file_formats() -> ValuesView[FileFormat]:
    """Return a list of supported file formats."""

class XslxData:
    """Class for handling data from an XSLX file."""
    @staticmethod
    def import_xslx(filename: PathLike[str]) -> XslxData | None:
        """Import data from an XSLX file."""

def save_patient_data(
    patient: patient.Patient, save_path: PathLike[str], file_format: str
) -> OSError | None:
    """Save the patiend data to a toml file."""

def toml_to_builtin(
    value: tomlkit.items.Table
    | tomlkit.items.Array
    | tomlkit.items.InlineTable
    | tomlkit.items.String
    | tomlkit.items.Integer
    | tomlkit.items.Float
    | util.TomlConvertibleType,
) -> util.TomlConvertibleType:
    """Recursively convert toml types to dicts and builtin types."""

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

def save_config(config: config.Config, file_path: str | None) -> None:
    """Save the config to a file."""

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
    patient_data: patient.Patient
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

def load_rules():
    """Load the rule file and register rule-based validators."""

def load_rule_text() -> None:
    """Load the rules as text for displaying."""

def save_csv(
    data: list[tuple[str, str | int | float | bool | date | datetime | None]]
    | dict[str, str | int | float | bool | date | datetime | None],
    filename: str,
    delimiter: str = ",",
) -> None:
    """Save data to a CSV file."""

def load_external_scores() -> None:
    """Load all score algorithms from resources/data/scores and store them in the resource manager.

    This function scans the scores directory for rule files, parses each file using
    score_from_text, and stores the parsed scores in the resource manager for use
    throughout the application. Includes defensive error handling for malformed files.
    """

def load_external_scores_background(max_workers: int = 4) -> threading.Thread:
    """Load all score algorithms in a background thread, using parallel loading."""
