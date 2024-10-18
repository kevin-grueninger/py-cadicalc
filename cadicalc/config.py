"""Config module for cadicalc.

Provides the Config class for managing configuration settings
"""

import logging
import tomllib as toml
from dataclasses import dataclass
from enum import Enum
from typing import Literal, Union


class Time(Enum):
    """Time enum for cadicalc. Base value is in seconds."""

    SECOND = 1
    MINUTE = 60
    HOUR = 3600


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
    log_level: Literal["DEBUG", "INFO", "WARNING", "ERROR", "CRITICAL"] = "DEBUG"
    log_file: str = "cadicalc.log"
    parameters_template: str | None = None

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
