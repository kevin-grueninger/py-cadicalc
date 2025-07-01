"""Config module for the config file managing configuration settings."""

import logging
import os
from dataclasses import dataclass
from enum import Enum
from typing import Any

import tomlkit

from .translate import Language, translate_by_key


class Time(Enum):
    """Time enum for  Base value is in seconds."""

    SECOND = 1
    MINUTE = 60
    HOUR = 3600


class LoggingLevel(Enum):
    """Logging levels for the logging module."""

    DEBUG = "DEBUG"
    INFO = "INFO"
    WARNING = "WARNING"
    ERROR = "ERROR"
    CRITICAL = "CRITICAL"


@dataclass
class Config:
    """Config for cadicalc with default values."""

    # pylint: disable=invalid-name
    version: str = "0.1.0"
    default_save_path: str = "cadicalc/data"
    autosave_interval: int = 5 * Time.MINUTE.value
    autosave: bool = True
    verbose: bool = True
    debug: bool = False
    logging: bool = True
    log_path: str = "cadicalc/logs"
    log_level: LoggingLevel = LoggingLevel.DEBUG
    log_file: str = "log"
    parameters_template: str | None = None
    language: Language = Language.English

    def __post_init__(self) -> None:
        """Check the config values after initialization."""
        for key, value in self.__dict__.items():
            if not self._check_type_match(key, value):
                # Pass the value to the constructor to get the correct type
                self.__dict__[key] = self.__dataclass_fields__[key].type(value)  # pylint: disable=no-member # false positive

    @staticmethod
    def _check_type_match(key: str, value: Any) -> bool:
        """Check wether the type matches the member definition."""
        return (
            key in Config.__dataclass_fields__.keys()  # pylint: disable=no-member # false positive
            and isinstance(value, Config.__dataclass_fields__[key].type)  # pylint: disable=no-member # false positive
        )

    # pylint: enable=invalid-name
    @staticmethod
    def from_dict(data: dict) -> "Config":
        """Create a Config object from a dictionary of data."""
        return Config(**data)

    @staticmethod
    def from_toml(filename: str) -> "Config":
        """Create a Config object from a TOML file.

        Args:
            filename: str: The path to the TOML file.

        Returns:
            Config: The Config object created from the TOML file.

        Raises:
            tomlkit.exceptions.ParseError: If the TOML file is invalid.
            OSError: If the file cannot be read.
        """
        content: str
        with open(filename, encoding="utf-8") as file:
            content = file.read()
        # check valid TOML
        return Config.from_dict(tomlkit.loads(content))

    def to_toml(self) -> str:
        """Convert the Config object to a TOML string."""
        doc = tomlkit.document()
        doc["version"] = self.version
        doc["default_save_path"] = self.default_save_path
        doc["autosave_interval"] = self.autosave_interval
        doc["autosave"] = self.autosave
        doc["verbose"] = self.verbose
        doc["debug"] = self.debug
        doc["logging"] = self.logging
        doc["log_path"] = self.log_path
        doc["log_level"] = self.log_level.value
        doc["log_file"] = self.log_file
        if self.parameters_template:
            doc["parameters_template"] = self.parameters_template
        doc["language"] = self.language.value
        return tomlkit.dumps(doc)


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
    logging.debug(translate_by_key("m_reading_config").format(path=filename))
    return Config.from_toml(filename)


def locate_config(base_path: str = ".") -> str | None:
    """Locate the config file in the base path and upwards."""
    # check if the config file exists in the base path
    search_dirs = [base_path, "cadicalc/data/", "config/", "data/"]
    for search_dir in search_dirs:
        config_path = os.path.join(search_dir, "config.toml")
        if os.path.isfile(config_path):
            return config_path
    logging.error(translate_by_key("m_no_config_found"))
