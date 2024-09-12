"""Config module for cadicalc.

Provides the Config class for managing configuration settings
"""

import logging
import tomllib as toml
from dataclasses import dataclass
from enum import Enum
from typing import Literal, Self


class Time(Enum):
    """Time enum for cadicalc. Base value is in seconds."""

    SECOND = 1
    MINUTE = 60
    HOUR = 3600


@dataclass
class Config:
    """Config for cadicalc with default values."""

    # pylint: disable=invalid-name
    VERSION: str = "0.1.0"
    DEFAULT_SAVE_PATH: str = "cadicalc/data"
    AUTOSAVE_INTERVAL: int = 5 * Time.MINUTE.value
    AUTOSAVE: bool = True
    VERBOSE: bool = True
    DEBUG: bool = False
    LOGGING: bool = True
    LOG_PATH: str = "cadicalc/logs"
    LOG_LEVEL: Literal["DEBUG", "INFO", "WARNING", "ERROR", "CRITICAL"] = "DEBUG"
    LOG_FILE: str = "cadicalc.log"

    # pylint: enable=invalid-name
    @staticmethod
    def from_dict(data: dict) -> "Config":
        """Create a Config object from a dictionary of data."""
        return Config(**data)

    @staticmethod
    def from_toml(filename: str) -> Self | toml.TOMLDecodeError:
        """Create a Config object from a TOML file."""
        # check valid TOML
        return Config.from_dict(toml.loads(open(filename, encoding="utf-8").read()))


def read_config(filename: str) -> Config | toml.TOMLDecodeError:
    """Read a config file and return a Config object."""
    logging.debug("Reading config file from `%s`.", filename)
    return Config.from_toml(filename)
