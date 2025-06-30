"""Module for importing data from files and parsing."""

import logging
import os
import threading
import zipfile
from concurrent.futures import ThreadPoolExecutor, as_completed
from dataclasses import dataclass
from datetime import date, datetime
from enum import Enum
from os import PathLike
from pathlib import Path
from types import NoneType
from typing import NewType, Optional, ValuesView

import tomlkit as toml
import tomlkit.items
import ujson as json

from . import config, patient, resource, util
from .parsers import rules
from .parsers.rules import Boolean, Number
from .score.core import score_from_text
from .translate import translate_by_key
from .validators import register_validator


def to_toml_item(value: util.TomlConvertibleType) -> util.TomlType:
    """Convert a value to a toml item."""
    if isinstance(value, util.TomlConvertibleType):
        return toml.item(value)


class FileFormat(Enum):
    """Supported file formats."""

    TOML = "toml"
    XLSX = "xslx"

    @staticmethod
    def from_str(fmt: str) -> "FileFormat | ValueError":
        """Return the file format from a string."""
        if fmt not in FileFormat.__members__:
            return ValueError(f"Invalid file format `{fmt}`.")
        return FileFormat[fmt.upper()]


def file_formats() -> ValuesView[FileFormat]:
    """Return a list of supported file formats."""
    return FileFormat.__members__.values()


# TODO implement Table data format
class XslxData:
    """Class for handling data from an XSLX file."""

    @staticmethod
    def import_xslx(filename: PathLike[str]) -> "XslxData | None":
        """Import data from an XSLX file."""


def save_patient_data(
    patient: patient.Patient,
    save_path: PathLike[str],
    file_format: str,
) -> OSError | None:
    """Save the patiend data to a toml file."""
    logging.info(translate_by_key("m_saving_patient_data").format(path=save_path))

    if file_format == "toml":
        with open(save_path, "w") as file:
            doc = patient.as_toml()
            file.write(doc.as_string())
    elif file_format == "xslx":
        msg = translate_by_key("m_xlsx_not_supported")
        logging.error(msg)
        raise NotImplementedError(msg)  # TODO implement XSLX saving
    else:
        msg = translate_by_key("m_unsupported_format").format(format=file_format)
        logging.error(msg)
        return OSError(msg)


def toml_to_builtin(
    value: (
        tomlkit.items.Table
        | tomlkit.items.Array
        | tomlkit.items.InlineTable
        | tomlkit.items.String
        | tomlkit.items.Integer
        | tomlkit.items.Float
        | util.TomlConvertibleType
    ),
) -> util.TomlConvertibleType:  # type: ignore
    """Recursively convert toml types to dicts and builtin types."""
    match value:
        case tomlkit.items.Table():
            return {k: toml_to_builtin(v) for k, v in value.items()}
        case tomlkit.items.Array():
            return [toml_to_builtin(v) for v in value]
        case tomlkit.items.InlineTable():
            return {k: toml_to_builtin(v) for k, v in value.items()}
        case tomlkit.items.String():
            return str(value.value)
        case tomlkit.items.Integer():
            return int(value.value)
        case tomlkit.items.Float():
            return float(value.value)
        case dict():
            return {k: toml_to_builtin(v) for k, v in value.items()}
        case list():
            return [toml_to_builtin(v) for v in value]
        case _:
            return value


def import_patient_data(filename: PathLike[str]) -> patient.Patient | OSError | None:
    """Import patient data from a file.

    Delegates to the appropriate import function based on the file extension
    or type.
    """
    logging.info(translate_by_key("m_loading_patient_data").format(path=filename))
    path = Path(filename)
    if not (path.exists() and path.is_file()):
        logging.error(translate_by_key("m_file_not_found").format(path=filename))
        return None

    try:
        match path.suffix:
            case ".toml":
                with open(filename, "r") as file:
                    doc = toml.loads(file.read())

                    doc = toml_to_builtin(doc)

                    return patient.Patient.from_toml(toml_data=doc)  # type: ignore
            case ".xslx":
                msg = translate_by_key("m_xlsx_not_supported")
                logging.error(msg)
                raise NotImplementedError(msg)  # TODO implement XSLX loading
            case _:
                msg = translate_by_key("m_unsupported_format").format(format=path.suffix)
                logging.error(msg)
                return None
    except OSError as e:
        logging.error(translate_by_key("m_error_reading_file").format(path=filename))
        return e
    except Exception as _e:
        logging.error(translate_by_key("m_error_parsing_file").format(path=filename))
        # TODO: add more specific error handling


# Save-file format:
# - json format
# - collection of many config and save files
# - zip everything
# - meta data file
# - resource files
# - parameters
# - possibly encryption


ChangeUri = NewType("ChangeUri", str)

ZIP_PATH_ALLOWD_CHARS = "abcdefghijklmnopqrstuvwxyzABCDEFGHIJKLMNOPQRSTUVWXYZ0123456789-_./"


@dataclass
class ZipPath(str):
    """Path to a file in a zip archive."""

    path: str

    def __new__(cls, path: str) -> "ZipPath":
        """Create a new instance of ZipPath."""
        instance = str.__new__(cls, path.replace("\\", "/"))
        return instance

    def __post_init__(self):
        invalid_chars = set(self.path) - set(ZIP_PATH_ALLOWD_CHARS)
        if invalid_chars:
            raise ValueError(f"Invalid characters in path: {''.join(invalid_chars)}")

    def __str__(self) -> str:
        return self.path

    def __repr__(self) -> str:
        return f"ZipPath({self.path})"


class ChangePath:
    """Exact location of a change in a save file.

    has format `path/to/file.ext:line_from:column_from::line_to:column_to`.
    """

    path: str
    entire_file: bool

    def __init__(self, path: ChangeUri | Path):
        if isinstance(path, Path):
            # entire file
            self.path = path.as_posix()
            self.entire_file = True
        else:
            self.path = path
            self.entire_file = False

    def file(self) -> Path:
        """Get the file path of the change."""
        if self.entire_file:
            return Path(self.path)
        else:
            path = self.path.split(":")[0]
            return Path(path)

    def __str__(self) -> str:
        return self.path

    def __repr__(self) -> str:
        return f"ChangePath({self.path})"

    def range(self) -> tuple[int, int, int, int] | None:
        """Get the range of the change."""
        if self.entire_file:
            return None
        else:
            parts = self.path.split(":")[1:]
            tup = tuple(map(int, parts))
            assert len(tup) == 4, "Invalid range"
            return tup


def save_config(config: config.Config, file_path: str | None) -> None:
    """Save the config to a file."""
    if file_path is None:
        file_path = (
            f"{config.default_save_path}/config.toml" if config.default_save_path else "config.toml"
        )

    if not (parent := Path(file_path).parent).exists():
        os.makedirs(parent)

    with open(file_path, "w") as file:
        doc = config.to_toml()
        file.write(doc)


class ChangeType(Enum):
    """Type of change."""

    ADD = "add"
    REMOVE = "remove"
    UPDATE = "update"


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
    change_history: Optional[list[Diff]]


@dataclass
class SaveFile:
    """Class for handling save files."""

    save_path: Path  # Path to the save file, zip format
    meta_data: MetaData
    config_files: list[ZipPath]
    patient_data: patient.Patient
    resource_files: dict[str, ZipPath]
    data_diff: list[Diff]
    is_loaded: bool = False

    def __init__(self, save_path: PathLike[str]):
        """Initialize the save file."""
        self.save_path = Path(save_path)

    def _list_files(self, archive: zipfile.ZipFile | None = None) -> list[ZipPath]:
        """List all files in the save file."""
        archive = archive or zipfile.ZipFile(self.save_path, "r")
        with archive as zf:
            return [ZipPath(n) for n in zf.namelist()]

    def _load_meta_data(self, archive: zipfile.ZipFile | None = None) -> None:
        """Load the meta data from the save file."""
        archive = archive or zipfile.ZipFile(self.save_path, "r")
        with archive as zf:
            with zf.open("meta.json") as f:
                doc = json.load(f)
                self.meta_data = MetaData(
                    version=doc["version"],
                    last_updated=datetime.fromisoformat(doc["last_updated"]),
                    creation_date=datetime.fromisoformat(doc["creation_date"]),
                    change_history=doc.get("change_history"),
                )

    def save(self) -> OSError | None:
        """Save the save file."""
        from . import __version__

        logging.info("Saving save file to `%s`.", self.save_path)

        with zipfile.ZipFile(self.save_path, "w") as zf:
            # save meta data
            with zf.open("meta.json", "w") as f:
                doc = {
                    "version": __version__,
                    "last_updated": datetime.now().isoformat(),
                    "creation_date": datetime.now().isoformat(),
                    "change_history": self.data_diff,
                }
                f.write(json.dumps(doc).encode("utf-8"))

            # save config files
            for file in self.config_files:
                zf.write(file, file)

            # save patient data
            with zf.open("patient.toml", "w") as f:
                doc = self.patient_data.as_toml()
                f.write(doc.as_string().encode("utf-8"))

            # save resource files
            for name, file in self.resource_files.items():
                with zf.open(file, "w") as f:
                    with open(name, "r") as src:
                        f.write(src.read().encode("utf-8"))

    def _load_config_files(self, file_list: list[ZipPath] | None = None) -> None:
        """Load the config files from the save file."""
        self.config_files = []
        file_list = file_list or self._list_files()
        for file in file_list:
            if file.startswith("config/"):
                self.config_files.append(file)

    def _load_patient_data(self, archive: zipfile.ZipFile | None = None) -> None:
        """Load the patient data from the save file."""
        archive = archive or zipfile.ZipFile(self.save_path, "r")
        with archive as zf:
            with zf.open("patient.toml") as f:
                doc = toml.parse(f.read())
                self.patient_data = patient.Patient.from_toml(doc)

    def _load_resource_files(self, file_list: list[ZipPath] | None = None) -> None:
        """Load the resource files from the save file."""
        self.resource_files = {}
        file_list = file_list or self._list_files()
        for file in file_list:
            if file.startswith("resources/"):
                self.resource_files[file] = file

    def load(self) -> OSError | None:
        """Load the save file."""
        logging.info("Loading save file from `%s`.", self.save_path)
        if not self.save_path.exists():
            logging.error("Save file `%s` not found.", self.save_path)
            return OSError(f"Save file `{self.save_path}` not found.")

        archive = zipfile.ZipFile(self.save_path, "r")
        files = self._list_files()
        self._load_meta_data(archive)
        self._load_patient_data(archive)
        self._load_config_files(files)
        self._load_resource_files(files)

        self.is_loaded = True

    def close(self) -> None:
        """Close the save file, clearing all data."""
        self.is_loaded = False
        self.meta_data = None  # type: ignore
        self.config_files = []
        self.patient_data = None  # type: ignore
        self.resource_files = {}
        self.data_diff = []
        self.save_path = Path("")

    def add_diff(self, diff: Diff) -> None:
        """Add a diff to the save file."""
        self.data_diff.append(diff)
        self.save()

    def get_diff(
        self, date: datetime | None, name: str | None, change: Change | None
    ) -> Diff | None:
        """Get a diff from the save file."""
        if date is not None:
            return self._get_diff_by_date(date)
        elif name is not None:
            return self._get_diff_by_name(name)
        elif change is not None:
            return self._get_diff_by_change(change)
        return None

    def _get_diff_by_date(self, date: datetime) -> Diff | None:
        """Get a diff by date."""
        for diff in self.data_diff:
            if diff.date == date:
                return diff
        return None

    def _get_diff_by_name(self, name: str) -> Diff | None:
        """Get a diff by name."""
        for diff in self.data_diff:
            if diff.date == name:
                return diff
        return None

    def _get_diff_by_change(self, change: Change) -> Diff | None:
        """Get a diff by change."""
        for diff in self.data_diff:
            if change in diff.changes:
                return diff
        return None


def load_rules():
    """Load the rule file and register rule-based validators."""
    with open("resources/data/validators.rule", "r") as file:
        content = file.read()
        _rules_raw = rules.parse_as_raw(content)
        _rules = rules.parse_rules(content)

        logging.info("Loaded %d rules.", len(_rules))
        with resource.ResourceManager.instance() as rm:
            rm.add_resource("data/rules", resource.Resource(_rules_raw))
            rm.add_resource("data/rules/validators", resource.Resource(_rules))

        # Register each rule as a validator
        # _rules is a dict: field_name -> {function, parameters}
        for field, rule_dict in _rules.items():
            param_names = rule_dict["parameters"]

            def make_validator(func, param_names):
                def validator(value):
                    v = value
                    if not isinstance(v, (Number, Boolean)):
                        try:
                            v = Number(number=v, unit=None)
                        except Exception:
                            return False
                    # Use the correct parameter name expected by the rule
                    if len(param_names) == 1:
                        kwargs = {param_names[0]: v}
                    else:
                        # If more than one parameter, only set the first; extend as needed
                        kwargs = {param_names[0]: v}
                    result = func(**kwargs)
                    if hasattr(result, "val"):
                        return bool(result.val)
                    return bool(result)

                return validator

            register_validator(field, make_validator(rule_dict["function"], param_names))


def load_rule_text():
    """Load the rules as text for displaying."""
    with open("resources/data/validators.rule", "r") as file:
        rule_string = file.read()
        parsed_rules = rules.parse_rules_string(rule_string)
        with resource.ResourceManager.instance() as rm:
            rm.add_resource(
                "data/rules/display", resource.Resource([str(rule) for rule in parsed_rules])
            )


def save_csv(
    data: list[tuple[str, (str | int | float | bool | date | datetime | NoneType)]]
    | dict[str, (str | int | float | bool | date | datetime | NoneType)],
    filename: str,
    delimiter: str = ",",
) -> None:
    """Save data to a CSV file."""
    import csv
    from pathlib import Path

    try:
        with open(Path(filename), mode="w", newline="") as file:
            writer = csv.writer(file, delimiter=delimiter)
            if isinstance(data, dict):
                for key, value in data.items():
                    writer.writerow([key, value])
            else:
                for row in data:
                    writer.writerow(row)
        logging.info("Saved data to `%s`.", filename)
    except OSError as e:
        logging.error("Error saving data to `%s`.", filename)
        raise e
    except Exception as e:
        logging.error("Error saving data to `%s`.", filename)
        raise e


def _validate_scores_directory(scores_dir: Path) -> bool:
    """Validate that the scores directory exists and is accessible.

    Args:
        scores_dir: Path to the scores directory

    Returns:
        True if directory is valid, False otherwise
    """
    if not scores_dir.exists() or not scores_dir.is_dir():
        logging.warning("Scores directory does not exist: %s", scores_dir)
        return False
    return True


def _find_score_files(scores_dir: Path) -> list[Path] | None:
    """Find all score files in the scores directory.

    Args:
        scores_dir: Path to the scores directory

    Returns:
        List of score file paths, or None if scanning failed
    """
    try:
        score_files = list(scores_dir.glob("*.txt"))
        logging.debug(
            "Found %d score files to process: %s", len(score_files), [f.name for f in score_files]
        )
        return score_files
    except OSError as e:
        logging.error("Failed to scan scores directory %s: %s", scores_dir, e)
        return None


def _read_score_file(score_file: Path) -> str | None:
    """Read and validate the content of a score file.

    Args:
        score_file: Path to the score file

    Returns:
        File content as string, or None if reading failed
    """
    try:
        with open(score_file, "r", encoding="utf-8") as f:
            file_content = f.read()
    except OSError as e:
        logging.error("Failed to read score file %s: %s", score_file.name, e)
        return None
    except UnicodeDecodeError as e:
        logging.error("Failed to decode score file %s (encoding issue): %s", score_file.name, e)
        return None

    if not file_content.strip():
        logging.warning("Score file %s is empty, skipping", score_file.name)
        return None

    return file_content


def _extract_score_name(score_file: Path) -> str:
    """Extract the score name from the filename.

    Args:
        score_file: Path to the score file

    Returns:
        Extracted score name with _rules suffix removed if present
    """
    score_name = score_file.stem
    if score_name.endswith("_rules"):
        score_name = score_name[:-6]  # Remove '_rules' suffix
    return score_name


def _parse_score_content(file_content: str, score_name: str) -> object | None:
    """Parse score content using score_from_text.

    Args:
        file_content: The score file content
        score_name: Name of the score

    Returns:
        Parsed score object, or None if parsing failed
    """
    try:
        score_obj = score_from_text(
            text=file_content, description=f"External score definition for {score_name}"
        )
        logging.debug(
            "Successfully parsed score '%s' with %d parameters and %d functions",
            score_name,
            len(score_obj.required_parameters),
            len(score_obj.functions),
        )
        return score_obj
    except ValueError as e:
        logging.error("Failed to parse score content for '%s': %s", score_name, e)
        return None
    except Exception as e:
        logging.error("Unexpected error parsing score '%s': %s", score_name, e)
        return None


def _store_score_in_resource_manager(
    score_obj: object, score_name: str, rm: resource.ResourceManager
) -> bool:
    """Store the parsed score in the resource manager.

    Args:
        score_obj: The parsed score object
        score_name: Name of the score
        rm: Resource manager instance

    Returns:
        True if storage succeeded, False otherwise
    """
    resource_key = f"scores/{score_name}"
    try:
        rm.add_resource(resource_key, resource.Resource(score_obj))
        logging.debug(
            "Successfully stored score '%s' in resource manager with key '%s'",
            score_name,
            resource_key,
        )
        return True
    except Exception as e:
        logging.error("Failed to store score '%s' in resource manager: %s", score_name, e)
        return False


def _process_single_score_file(score_file: Path, rm: resource.ResourceManager) -> bool:
    """Process a single score file through the complete pipeline.

    Args:
        score_file: Path to the score file to process
        rm: Resource manager instance

    Returns:
        True if processing succeeded, False otherwise
    """
    logging.debug("Processing score file: %s", score_file.name)

    # Read file content
    file_content = _read_score_file(score_file)
    if file_content is None:
        return False

    # Extract score name
    score_name = _extract_score_name(score_file)
    logging.debug("Parsing score '%s' from file %s", score_name, score_file.name)

    # Parse score content
    score_obj = _parse_score_content(file_content, score_name)
    if score_obj is None:
        return False

    # Store in resource manager
    return _store_score_in_resource_manager(score_obj, score_name, rm)


def _log_loading_summary(loaded_scores: int, failed_scores: int, scores_dir: Path) -> None:
    """Log a summary of the score loading results.

    Args:
        loaded_scores: Number of successfully loaded scores
        failed_scores: Number of failed score loads
        scores_dir: Path to the scores directory
    """
    if loaded_scores > 0:
        logging.info("Successfully loaded %d external scores into resource manager", loaded_scores)

    if failed_scores > 0:
        logging.warning("Failed to load %d score files", failed_scores)

    if loaded_scores == 0 and failed_scores == 0:
        logging.info("No score files processed from directory: %s", scores_dir)

    logging.debug(
        "External score loading completed. Loaded: %d, Failed: %d", loaded_scores, failed_scores
    )


def load_external_scores() -> None:
    """Load all score algorithms from resources/data/scores and store them in the resource manager.

    This function scans the scores directory for rule files, parses each file using
    score_from_text, and stores the parsed scores in the resource manager for use
    throughout the application. Includes defensive error handling for malformed files.
    """
    scores_dir = Path("resources/data/scores")

    logging.debug("Starting external score loading from directory: %s", scores_dir)

    # Validate scores directory
    if not _validate_scores_directory(scores_dir):
        return

    # Find score files
    score_files = _find_score_files(scores_dir)
    if score_files is None:
        return

    if not score_files:
        logging.warning("No score files found in directory: %s", scores_dir)
        return

    # Process each score file
    loaded_scores = 0
    failed_scores = 0

    with resource.ResourceManager.instance() as rm:
        for score_file in score_files:
            try:
                if _process_single_score_file(score_file, rm):
                    loaded_scores += 1
                else:
                    failed_scores += 1
            except Exception as e:
                logging.error("Unexpected error processing score file %s: %s", score_file.name, e)
                failed_scores += 1

    # Log summary
    _log_loading_summary(loaded_scores, failed_scores, scores_dir)


def load_external_scores_background(max_workers: int = 4) -> threading.Thread:
    """Load all score algorithms in a background thread, using parallel loading."""

    def _background_task():
        scores_dir = Path("resources/data/scores")
        logging.debug("Starting external score loading from directory: %s", scores_dir)
        if not _validate_scores_directory(scores_dir):
            return
        score_files = _find_score_files(scores_dir)
        if score_files is None:
            return
        if not score_files:
            logging.warning("No score files found in directory: %s", scores_dir)
            return
        loaded_scores = 0
        failed_scores = 0
        with resource.ResourceManager.instance() as rm:
            with ThreadPoolExecutor(max_workers=max_workers) as executor:
                future_to_file = {
                    executor.submit(_process_single_score_file, score_file, rm): score_file
                    for score_file in score_files
                }
                for future in as_completed(future_to_file):
                    score_file = future_to_file[future]
                    try:
                        result = future.result()
                        if result:
                            loaded_scores += 1
                        else:
                            failed_scores += 1
                    except Exception as e:
                        logging.error(
                            "Unexpected error processing score file %s: %s", score_file.name, e
                        )
                        failed_scores += 1
        _log_loading_summary(loaded_scores, failed_scores, scores_dir)

    thread = threading.Thread(target=_background_task, name="ScoreLoaderThread", daemon=True)
    thread.start()
    return thread
