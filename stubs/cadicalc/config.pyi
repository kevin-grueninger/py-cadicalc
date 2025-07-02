from dataclasses import dataclass
from enum import Enum

from .translate import Language as Language
from .translate import translate_by_key as translate_by_key

class Time(Enum):
    """Time enum for  Base value is in seconds."""

    SECOND: int
    MINUTE: int
    HOUR: int

class LoggingLevel(Enum):
    """Logging levels for the logging module."""

    DEBUG: str
    INFO: str
    WARNING: str
    ERROR: str
    CRITICAL: str

@dataclass
class Config:
    """Config for cadicalc with default values."""

    version: str = ...
    default_save_path: str = ...
    autosave_interval: int = ...
    autosave: bool = ...
    verbose: bool = ...
    debug: bool = ...
    logging: bool = ...
    log_path: str = ...
    log_level: LoggingLevel = ...
    log_file: str = ...
    parameters_template: str | None = ...
    language: Language = ...
    def __post_init__(self) -> None:
        """Check the config values after initialization."""
    @staticmethod
    def from_dict(data: dict) -> Config:
        """Create a Config object from a dictionary of data."""
    @staticmethod
    def from_toml(filename: str) -> Config:
        """Create a Config object from a TOML file.

        Args:
            filename: str: The path to the TOML file.

        Returns:
            Config: The Config object created from the TOML file.

        Raises:
            tomlkit.exceptions.ParseError: If the TOML file is invalid.
            OSError: If the file cannot be read.
        """
    def to_toml(self) -> str:
        """Convert the Config object to a TOML string."""

def read_config(filename: str) -> Config:
    """Read a config file and return a Config object.

    Args:
        filename: str: The path to the config file.

    Returns:
        Config: The Config object created from the config file.

    Raises:
        tomlkit.exceptions.ParseError: If the TOML file is invalid.
        OSError: If the file cannot be read.
    """

def locate_config(base_path: str = ".") -> str | None:
    """Locate the config file in the base path and upwards."""
