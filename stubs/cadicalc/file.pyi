import threading
from dataclasses import dataclass
from datetime import date, datetime
from enum import Enum
from os import PathLike
from pathlib import Path
from types import NoneType as NoneType
from typing import Any, ValuesView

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
    patient: patient.Patient,
    save_path: PathLike[str],
    file_format: str,
    use_new_format: bool = True,
    config_data: config.Config | None = None,
    resource_files: dict[str, PathLike[str]] | None = None,
    previous_save_file: SaveFile | None = None,
) -> OSError | None:
    """Save the patient data to a file.

    Args:
        patient: Patient data to save
        save_path: Path where to save the file
        file_format: Format to save in ('toml', 'xlsx', 'zip')
        use_new_format: Whether to use the new SaveFile format (default: True)
        config_data: Optional config data to include in SaveFile
        resource_files: Optional resource files to include in SaveFile
        previous_save_file: Previous SaveFile for change tracking
    """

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
    or type. Supports both legacy formats (.toml, .xlsx) and new SaveFile format (.zip).
    """

ChangeUri: Incomplete
ZIP_PATH_ALLOWD_CHARS: str

class ZipPath(str):
    """Path to a file in a zip archive."""
    def __new__(cls, path: str) -> ZipPath:
        """Create a new instance of ZipPath."""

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
    def to_dict(self) -> dict[str, Any]:
        """Convert to JSON-serializable dictionary."""

@dataclass
class Diff:
    """Data difference between two versions."""

    date: datetime
    changes: list[Change]
    data: dict[str, util.TomlType]
    def to_dict(self) -> dict[str, Any]:
        """Convert to JSON-serializable dictionary."""

@dataclass
class MetaData:
    """Meta data for a save file."""

    version: str
    last_updated: datetime
    creation_date: datetime
    change_history: list[Diff] | None

class SaveFile:
    """Class for handling save files."""

    save_path: Incomplete
    meta_data: Incomplete
    config_files: Incomplete
    config_data: Incomplete
    patient_data: Incomplete
    resource_files: Incomplete
    data_diff: Incomplete
    is_loaded: bool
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

def save_patient_data_advanced(
    patient: patient.Patient,
    save_path: PathLike[str],
    config_data: config.Config | None = None,
    resource_files: dict[str, PathLike[str]] | None = None,
    previous_save_file: SaveFile | None = None,
) -> OSError | None:
    """Save patient data using the advanced SaveFile format.

    Args:
        patient: Patient data to save
        save_path: Path where to save the file (.zip extension recommended)
        config_data: Optional config data to include
        resource_files: Optional resource files to include
        previous_save_file: Previous SaveFile for change tracking
    """

def import_patient_data_advanced(filename: PathLike[str]) -> patient.Patient | OSError | None:
    """Import patient data from a SaveFile (.zip format).

    Args:
        filename: Path to the SaveFile (.zip)

    Returns:
        Patient object, OSError if failed, or None if file not found
    """

def convert_legacy_to_savefile(
    legacy_file: PathLike[str], output_file: PathLike[str], config_data: config.Config | None = None
) -> OSError | None:
    """Convert a legacy patient file (.toml) to the new SaveFile format (.zip).

    Args:
        legacy_file: Path to the legacy .toml file
        output_file: Path for the new .zip SaveFile
        config_data: Optional config data to include

    Returns:
        None if successful, OSError if failed
    """

def detect_file_format(filename: PathLike[str]) -> str:
    """Detect the file format based on extension and content.

    Args:
        filename: Path to the file

    Returns:
        File format string: 'toml', 'zip', 'xlsx', or 'unknown'
    """

def calculate_patient_diff(
    old_patient: patient.Patient, new_patient: patient.Patient
) -> Diff | None:
    """Calculate the difference between two patient objects.

    Args:
        old_patient: Previous patient data
        new_patient: Current patient data

    Returns:
        Diff object containing the changes, or None if no changes detected
    """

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

class SaveFileManager:
    """Manages SaveFile instances and tracks changes for diff generation."""

    current_save_file: Incomplete
    current_patient: Incomplete
    last_save_path: Incomplete
    config_data: Incomplete
    resource_files: Incomplete
    def __init__(self) -> None:
        """Initialize the SaveFile manager."""
    def load_from_file(self, file_path: PathLike[str]) -> patient.Patient | OSError | None:
        """Load a patient from file and track the SaveFile state.

        Args:
            file_path: Path to the file to load

        Returns:
            Patient data if successful, OSError if failed, None if not found
        """
    def save_to_file(
        self,
        patient_data: patient.Patient,
        file_path: PathLike[str],
        file_format: str | None = None,
        force_legacy: bool = False,
    ) -> OSError | None:
        """Save patient data with change tracking.

        Args:
            patient_data: Patient data to save
            file_path: Path where to save
            file_format: File format ('toml', 'zip', or auto-detect)
            force_legacy: Force use of legacy format

        Returns:
            None if successful, OSError if failed
        """
    def set_config_data(self, config_data: config.Config) -> None:
        """Set the config data to include in SaveFiles."""
    def add_resource_file(self, name: str, file_path: PathLike[str]) -> None:
        """Add a resource file to include in SaveFiles."""
    def clear_state(self) -> None:
        """Clear the current state."""
    def has_changes(self, new_patient: patient.Patient) -> bool:
        """Check if there are changes compared to the current patient.

        Args:
            new_patient: Patient data to compare

        Returns:
            True if there are changes, False otherwise
        """
    def get_change_summary(self, new_patient: patient.Patient) -> str:
        """Get a human-readable summary of changes.

        Args:
            new_patient: Patient data to compare against current state

        Returns:
            String summary of changes
        """

def get_save_file_manager() -> SaveFileManager:
    """Get the global SaveFile manager instance."""

def save_patient_data_simple(
    patient_data: patient.Patient, file_path: PathLike[str], use_legacy: bool = False
) -> OSError | None:
    """Simplified save function that uses the new SaveFile system by default.

    Args:
        patient_data: Patient data to save
        file_path: Path where to save the file
        use_legacy: If True, forces legacy TOML format

    Returns:
        None if successful, OSError if failed
    """

def load_patient_data_simple(file_path: PathLike[str]) -> patient.Patient | OSError | None:
    """Simplified load function that handles both formats and tracks state.

    Args:
        file_path: Path to the patient file

    Returns:
        Patient data if successful, OSError if failed, None if not found
    """

def migrate_legacy_file(
    legacy_path: PathLike[str], new_path: PathLike[str] | None = None
) -> OSError | None:
    """Migrate a legacy patient file to the new SaveFile format.

    Args:
        legacy_path: Path to the legacy file (.toml)
        new_path: Path for the new file (.zip). If None, replaces extension

    Returns:
        None if successful, OSError if failed
    """

def check_file_needs_migration(file_path: PathLike[str]) -> bool:
    """Check if a file is in legacy format and should be migrated.

    Args:
        file_path: Path to check

    Returns:
        True if file is legacy format and should be migrated
    """
