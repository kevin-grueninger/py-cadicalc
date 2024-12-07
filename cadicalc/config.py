"""Config module for the config file managing configuration settings."""

import logging
import tomllib as toml
from dataclasses import dataclass
from enum import Enum
from typing import Any, Literal, Union, get_type_hints

from cadicalc.translate import Language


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

    def from_toml(self, value: str) -> "LoggingLevel":
        """Return the LoggingLevel from a string."""
        return LoggingLevel(value)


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
                self.__dict__[key] = self.__dataclass_fields__[key].type(value)

    @staticmethod
    def _check_type_match(key: str, value: Any) -> bool:
        """Check wether the type matches the member definition."""
        return key in Config.__dataclass_fields__.keys() and isinstance(
            value, Config.__dataclass_fields__[key].type
        )

    # pylint: enable=invalid-name
    @staticmethod
    def from_dict(data: dict) -> "Config":
        """Create a Config object from a dictionary of data."""
        return Config(**data)

    @staticmethod
    def from_toml(filename: str) -> Union["Config", toml.TOMLDecodeError, OSError]:
        """Create a Config object from a TOML file."""
        content: str
        try:
            with open(filename, encoding="utf-8") as file:
                if isinstance(file, OSError):
                    return file
                content = file.read()
            # check valid TOML
            return Config.from_dict(toml.loads(content))
        except OSError as error:
            return error


def read_config(filename: str) -> Config | toml.TOMLDecodeError | OSError:
    """Read a config file and return a Config object."""
    logging.debug("Reading config file from `%s`.", filename)
    return Config.from_toml(filename)
