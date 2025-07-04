from dataclasses import dataclass
from datetime import date as datetime_date
from enum import Enum

import aenum
from _typeshed import Incomplete

from ... import country as country
from ... import resource as resource
from ... import util as util

@dataclass
class Date(util.AsDict):
    """Date of an event."""

    year: int
    month: int
    day: int
    def as_toml(self) -> str:
        """Return the date as a TOML-compatible string."""
    @staticmethod
    def from_string(date_string: str) -> Date:
        """Convert a string in YYYY-MM-DD format to a Date object."""
    @staticmethod
    def from_toml(value: str | datetime_date) -> Date:
        """Convert a TOML string or datetime.date object to a Date object."""

Dob: Incomplete

class Sex(Enum):
    """Sex of a patient."""

    Male: str
    Female: str
    Other: str
    def as_toml(self) -> str:
        """Return the sex as a string for toml serialization."""
    @staticmethod
    def from_toml(value: str) -> Sex:
        """Convert a string to Sex."""

class SmokingStatus(Enum):
    """Smoking status of a patient."""

    Never: str
    Former: str
    Current: str
    def as_toml(self) -> str:
        """Return the smoking status as a string for toml serialization."""
    @staticmethod
    def from_toml(value: str) -> SmokingStatus:
        """Convert a string to SmokingStatus."""

class Ethnicity(aenum.Enum):
    """Ethnicity of the patient.

    Will be filled dynamically from resources/data/ethnicities.txt.
    """
    @staticmethod
    def from_toml(value: str) -> Ethnicity:
        """Create an instance of the enum from a toml string."""
    def as_toml(self) -> str:
        """Append to a toml document."""

rm: Incomplete
ethnicities_path: Incomplete
ethnicities: Incomplete
adjectives: Incomplete
