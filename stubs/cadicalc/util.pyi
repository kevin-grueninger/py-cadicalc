from dataclasses import Field, dataclass
from datetime import date, datetime
from enum import Enum
from types import UnionType
from typing import Any, Generic, Iterable, Literal, Self, TypeVar

import tomlkit.items
from _typeshed import Incomplete

class Validate:
    """Base class for validated classes."""
    def is_valid(self) -> bool: ...

class AsDict:
    """Mixin class for dataclasses to convert to a dictionary."""
    def as_dict(self) -> dict[str, Any]:
        """Return the dataclass as a dictionary."""

SimpleTableType: Incomplete
simple_table_types: Incomplete

class AsSimpleTableData:
    """Mixin class for dataclasses to convert to a simple built-in type."""
    def as_simple_table_data(self) -> SimpleTableType:
        """Return the dataclass as a list of values."""

def flatten_list(nested_list: list) -> list:
    """Flatten a list of lists recursively."""

def flatten_dict_to_list(d: dict) -> list:
    """Flatten a dictionary to a list of values recursively."""

def flatten_preserve_keys(d: dict) -> list:
    """Flatten a dictionary to a list of values recursively, preserving keys as dot notation."""

T = TypeVar("T")
B = TypeVar("B", int, float)
TomlConvertibleType = str | int | float | bool | list | dict | date | datetime
tomlconvertible: Incomplete
TomlType: Incomplete

class TomlSerializable:
    """Base class for toml serialization."""
    def as_toml(self) -> TomlType | ValueError:
        """Return the object as a string for toml serialization."""

def is_toml_serializable(obj: object) -> bool:
    """Check if an object is toml serializable."""

class Validator(Generic[T]):
    """Base class for validating data."""
    def validate(self, value: T) -> None | ValueError:
        """Validate the data."""

class RangeValidator(Generic[B], Validator[B]):
    """Validates data within a range."""

    min_value: Incomplete
    max_value: Incomplete
    only_warning: Incomplete
    def __init__(self, min_value: B, max_value: B, only_warning: bool = False) -> None: ...
    def validate(self, value: B) -> ValueError | None:
        """Validate the data."""

def range_validated_field(min_value: B, max_value: B, only_warning: bool = False) -> Field:
    """Return a field with a range validator."""

def validated_field(validator: Validator[T]) -> Field:
    """Return a field with a custom validator."""

def dataclass_field_name(obj, _field: str) -> str:
    """Return the name of the field in the dataclass."""

def dataclass_field_type_generic(obj, _field: str):
    """Return the type of the field in the dataclass generics."""

class DosageUnitName(Enum):
    """Dosage unit of the drug."""

    mg: str
    g: str
    ml: str
    def as_toml(self) -> str:
        """Return the dosage unit as a string for toml serialization."""

class TimeInterval(Enum):
    """Time interval of the drug."""

    day: str
    week: str
    month: str
    def as_toml(self) -> str:
        """Return the time interval as a string for toml serialization."""
    def convert(self, to: Self) -> float | Literal[7] | Literal[30] | Literal[4] | Literal[1]:
        """Convert the time interval to another time interval."""

@dataclass
class Concentration(AsDict):
    """Concentration of the drug."""

    unit: DosageUnitName | None
    time: TimeInterval | None
    def __post_init__(self) -> None: ...
    def as_toml(self) -> str:
        """Return the concentration as a string for toml serialization."""
    @staticmethod
    def from_toml(value: str) -> Concentration:
        """Return the concentration from a string."""

@dataclass
class Dosage(AsDict):
    """Dosage of the drug."""

    concentration: Concentration
    amount: int
    def as_toml(self) -> str:
        """Return the dosage as a string for toml serialization."""
    @staticmethod
    def from_toml(value: str) -> Dosage:
        """Return the dosage from a string."""

@dataclass
class Drug(AsDict):
    """Drug details."""

    name: str | None
    dosage: Dosage | None
    producer: str | None
    def __post_init__(self) -> None:
        """Initialize default values if needed."""
    def as_toml(self) -> tomlkit.items.InlineTable | bool:
        """Return the drug as a string for toml serialization."""
    def as_value_list(self) -> list[str]:
        """Return the drug as a list for toml serialization."""
    @staticmethod
    def from_toml(value: tomlkit.items.InlineTable | bool | str | dict | None) -> Drug:
        """Return the drug from a string or table.

        Args:
            value: The value to convert, can be a string, bool, or InlineTable

        Returns:
            A Drug instance
        """
    def convert_dosage(
        self, duration: Literal["day", "week", "month"] | TimeInterval
    ) -> int | float:
        """Convert the dosage to a different duration."""

height_field_validator: Incomplete
weight_field_validator: Incomplete
bmi_field_validator: Incomplete

def get_type_name(t: type | UnionType) -> str:
    """Return the name of the type or union type.

    Args:
        t: The type or union type to get the name of.

    Returns:
        The name of the type or union type as a string.
    """

PrimitiveTypes: Incomplete

def resolve_type(t: type | UnionType) -> str:
    """Recursively resolve the type until a primitive field is found.

    Args:
        t: The type or union type to resolve.

    Returns:
        The resolved type name as a string.
    """

def get_enum_values(t: Enum) -> list[str]:
    """Return the values of an enum type.

    Args:
        t: The enum type to get the values of.

    Returns:
        The values of the enum type as a list of strings.
    """

def get_optional_type(field_type: type | UnionType) -> type | None:
    """Retrieve the type of the optional value even if it is set to None."""

HAZARD_RATIO_KEY_MAP: Incomplete
BCN_BIO_KEY_MAP: Incomplete
CLINICAL_DATA_KEY_MAP: Incomplete

def parameter_to_key_map(
    key: str, key_map: Literal["hazard_ratios", "bcn_bio", "clinical_data"]
) -> str | None:
    """Convert a parameter key to a resource key, for this we need to invert the keymaps."""

def translate_resource_key(
    key: str, source: Literal["hazard_ratios", "bcn_bio", "clinical_data"]
) -> str | None:
    """Translate a key from a resource file to the parameter name.

    Args:
        key: The key to translate
        source: The source file type ('hazard_ratios', 'bcn_bio', or 'clinical_data')

    Returns:
        The translated key name or None if no mapping exists
    """

def extract_parameters_for_score(
    params: dict, score_type: Literal["chads_vasc", "bcn_bio", "smart"]
) -> dict:
    """Extract and convert parameters needed for a specific score calculation.

    Args:
        params: Dictionary containing patient parameters
        score_type: Type of score ('chads_vasc', 'bcn_bio', or 'smart')

    Returns:
        Dictionary containing only the needed parameters with converted values
    """

def parse_radar_graph_config(graph_config: dict, parameter_data: dict) -> list[dict]:
    """Parse radar graph configuration and return normalized data.

    Args:
        graph_config: Graph configuration from JSON
        parameter_data: Data containing the parameter values

    Returns:
        List of dictionaries containing the graph data for each parameter
    """

class Matrix:
    """Matrix in row-major order."""
    def __init__(self, data: list[float], rows: int, cols: int) -> None: ...
    @staticmethod
    def from_dims(rows: int, cols: int) -> Matrix:
        """Create a matrix with zeros of the given dimensions."""
    def __getitem__(self, key: tuple[int | slice, int | slice]) -> list[float] | float: ...
    def __setitem__(
        self, key: tuple[int | slice, int | slice], value: float | list[float] | range
    ): ...
    def rows(self) -> int:
        """Return the number of rows in the matrix."""
    def cols(self) -> int:
        """Return the number of columns in the matrix."""
    def row(self, index: int) -> list[float]:
        """Return the indexed row of the matrix."""
    def col(self, index: int) -> list[float]:
        """Return the indexed column of the matrix."""

def fuzzy_match(
    input: str, db: Iterable[str], threshold: float = 0.6, best_n: int = 1
) -> str | list[str] | None:
    """Fuzzy match a string against a list of strings.

    Args:
        input: The string to match
        db: The list of strings to match against
        threshold: The similarity threshold for a match
        best_n: Return the best n matches, return single value if n=1

    Returns:
        The matched string or None if no match is found
    """

def get_bcn_bio_keys() -> list[str]:
    """Return the keys for the BCN-BIO score."""

def get_hazard_ratio_keys() -> list[str]:
    """Return the keys for the Hazard Ratios."""

def get_clinical_data_keys() -> list[str]:
    """Return the keys for the clinical data."""

def get_chads_vasc_keys() -> list[str]:
    """Return the keys for the CHADS-VASC score."""

def get_smart_keys() -> list[str]:
    """Return the keys for the SMART score."""

def object_to_dict(obj: Any) -> dict | str | int | float | bool | date | datetime | Dob | None:
    """Convert an object to a dictionary."""

def convert_to_json_serializable(obj: object) -> object:
    """Convert an object to a JSON-serializable format.

    Args:
        obj: The object to convert

    Returns:
        A JSON-serializable version of the object
    """

def get_default_locale_txt() -> str:
    """Get a fallback default locale for the application."""

def get_system_locale() -> str:
    """Get the system locale in a format suitable for use in the application."""
