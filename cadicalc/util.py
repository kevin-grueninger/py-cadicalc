"""Utility functions for the cadicalc package."""

# TODO implement loaders and validators
import locale
import logging
import os
import re
from dataclasses import Field, dataclass, field
from datetime import date, datetime
from enum import Enum
from types import NoneType, UnionType
from typing import (
    Any,
    Generic,
    Iterable,
    Literal,
    Optional,
    Self,
    TypeVar,
    Union,
    get_args,
    get_origin,
)

import aenum
import tomlkit
import tomlkit.items

# from cadicalc.patient import Patient


class Validate:
    """Base class for validated classes."""

    def is_valid(self) -> bool:
        raise NotImplementedError("Subclasses must implement validate method.")


class AsDict:
    """Mixin class for dataclasses to convert to a dictionary."""

    def as_dict(self) -> dict[str, Any]:
        """Return the dataclass as a dictionary."""
        return {k: object_to_dict(v) for k, v in self.__dict__.items()}


SimpleTableType = Union[str, int, float, bool, date, datetime, Enum, aenum.Enum, NoneType]
simple_table_types = (str, int, float, bool, date, datetime, Enum, aenum.Enum, NoneType)


class AsSimpleTableData:
    """Mixin class for dataclasses to convert to a simple built-in type."""

    def as_simple_table_data(self) -> SimpleTableType:
        """Return the dataclass as a list of values."""
        ...


def flatten_list(nested_list: list) -> list:
    """Flatten a list of lists recursively."""
    flattened_list = []
    for v in nested_list:
        if isinstance(v, list):
            flattened_list.extend(flatten_list(v))
        else:
            flattened_list.append(v)
    return flattened_list


def flatten_dict_to_list(d: dict) -> list:
    """Flatten a dictionary to a list of values recursively."""
    flattened_list = []
    for v in d.values():
        if isinstance(v, dict):
            flattened_list.extend(flatten_dict_to_list(v))
        else:
            flattened_list.append(v)
    return flattened_list


def flatten_preserve_keys(d: dict) -> list:
    """Flatten a dictionary to a list of values recursively, preserving keys as dot notation."""
    flattened_list = []
    for k, v in d.items():
        if isinstance(v, dict):
            flattened_list.extend(
                flatten_preserve_keys({f"{k}.{sub_k}": sub_v for sub_k, sub_v in v.items()})
            )
        else:
            flattened_list.append((k, v))
    return flattened_list


T = TypeVar("T")
# comparable bound type
B = TypeVar("B", int, float)

TomlConvertibleType = Union[str, int, float, bool, list, dict, date, datetime]
tomlconvertible = (str, int, float, bool, list, dict, date, datetime)
TomlType = Union[
    tomlkit.items.String,
    tomlkit.items.Integer,
    tomlkit.items.Float,
    tomlkit.items.Bool,
    tomlkit.items.Array,
    tomlkit.items.Table,
    tomlkit.items.InlineTable,
    tomlkit.items.DateTime,
    tomlkit.items.AoT,
    tomlkit.items.Date,
    dict["TomlType", "TomlType"],
]


class TomlSerializable:
    """Base class for toml serialization."""

    def as_toml(self) -> TomlType | ValueError:
        """Return the object as a string for toml serialization."""
        raise NotImplementedError


def normalize_choice_token(value: str) -> str:
    """Normalize free-form choice labels for robust comparisons."""
    replacements = {
        "ä": "ae",
        "ö": "oe",
        "ü": "ue",
        "ß": "ss",
    }

    normalized = value.strip().lower()
    for src, target in replacements.items():
        normalized = normalized.replace(src, target)
    normalized = re.sub(r"[^a-z0-9]+", "_", normalized)
    return normalized.strip("_")


def _normalize_bool_token(value: str) -> str:
    """Normalize tokens used to express tri-state boolean values."""
    return normalize_choice_token(value).replace("_", "")


_BOOL_TRUE_KEYWORDS = frozenset(
    _normalize_bool_token(token)
    for token in ("true", "t", "yes", "y", "1", "ja", "j", "wahr", "oui", "si")
)

_BOOL_FALSE_KEYWORDS = frozenset(
    _normalize_bool_token(token)
    for token in ("false", "f", "no", "n", "0", "nein", "kein", "keine", "aus", "non")
)

_BOOL_NONE_KEYWORDS = frozenset(
    _normalize_bool_token(token)
    for token in (
        "",
        "unknown",
        "none",
        "null",
        "na",
        "n/a",
        "n.a.",
        "unbekannt",
        "nicht bekannt",
        "nicht angegeben",
        "keine angabe",
        "k.a.",
        "ka",
        "?",
        "-",
    )
)

_NONE_KEYWORDS = frozenset(
    normalize_choice_token(token)
    for token in (
        "",
        "unknown",
        "none",
        "null",
        "na",
        "n/a",
        "n.a.",
        "unbekannt",
        "nicht bekannt",
        "nicht angegeben",
        "keine angabe",
        "k.a.",
        "ka",
        "?",
        "-",
    )
)

_TRI_STATE_SERIALIZATION = {True: "yes", False: "no", None: "unknown"}


def is_none_token(value: object) -> bool:
    """Return True if value represents a textual "no data" token."""
    candidate = _maybe_unwrap_scalar(value)
    if candidate is None:
        return True
    if isinstance(candidate, str):
        token = normalize_choice_token(candidate)
        stripped = token.replace("_", "")
        return token in _NONE_KEYWORDS or stripped in _BOOL_NONE_KEYWORDS
    return False


def _maybe_unwrap_scalar(value: object) -> object:
    """Extract wrapped scalar values from tomlkit-like containers."""
    if hasattr(value, "unwrap") and callable(value.unwrap):  # type: ignore[attr-defined]
        return value.unwrap()  # type: ignore[attr-defined]
    if hasattr(value, "value") and not isinstance(value, dict):  # type: ignore[attr-defined]
        return value.value  # type: ignore[attr-defined]
    return value


def coerce_tri_state_bool(value: object) -> Optional[bool]:
    """Convert free-form values into tri-state boolean semantics."""
    candidate = _maybe_unwrap_scalar(value)
    if candidate is not value:
        return coerce_tri_state_bool(candidate)

    if candidate is None:
        return None
    if isinstance(candidate, bool):
        return candidate
    if isinstance(candidate, (int, float)):
        if candidate == 1:
            return True
        if candidate == 0:
            return False
        raise ValueError(f"Cannot interpret numeric value {candidate!r} as tri-state boolean.")
    if isinstance(candidate, str):
        token = _normalize_bool_token(candidate)
        if token in _BOOL_TRUE_KEYWORDS:
            return True
        if token in _BOOL_FALSE_KEYWORDS:
            return False
        if token in _BOOL_NONE_KEYWORDS:
            return None
        raise ValueError(f"Cannot interpret string value {candidate!r} as tri-state boolean.")

    raise ValueError(
        f"Cannot interpret value of type {type(candidate).__name__} as tri-state boolean."
    )


def serialize_tri_state_bool(value: Optional[bool]) -> str:
    """Serialize a tri-state boolean into the CSV-aligned vocabulary."""
    if value in _TRI_STATE_SERIALIZATION:
        return _TRI_STATE_SERIALIZATION[value]
    raise ValueError(f"Unsupported tri-state boolean value: {value!r}")


def is_toml_serializable(obj: object) -> bool:
    """Check if an object is toml serializable."""
    return isinstance(obj, TomlSerializable) or (
        hasattr(obj, "as_toml") and callable(obj.as_toml)  # type: ignore[attr-defined]
    )


class Validator(Generic[T]):
    """Base class for validating data."""

    # pylint: disable=unused-argument
    def validate(self, value: T) -> None | ValueError:
        """Validate the data."""
        raise NotImplementedError


class RangeValidator(Generic[B], Validator[B]):
    """Validate numeric data within an inclusive range."""

    def __init__(
        self,
        min_value: B | None,
        max_value: B | None,
        only_warning: bool = False,
    ) -> None:
        self.min_value = min_value
        self.max_value = max_value
        self.only_warning = only_warning

    def validate(self, value: B) -> None | ValueError:
        """Return ValueError if the provided value lies outside the range."""
        if self.min_value is not None and value < self.min_value:
            message = f"{value} < {self.min_value}"
            return None if self.only_warning else ValueError(message)
        if self.max_value is not None and value > self.max_value:
            message = f"{value} > {self.max_value}"
            return None if self.only_warning else ValueError(message)
        return None


def validated_field(validator: Validator[T]) -> Field:
    """Attach a validator instance via dataclass field metadata."""
    return field(default=None, metadata={"validator": validator})  # type: ignore[return-value]


def range_validated_field(
    min_value: B | None,
    max_value: B | None,
    only_warning: bool = False,
) -> Field:
    """Return a dataclass field configured with a range validator."""
    return validated_field(RangeValidator(min_value, max_value, only_warning))


def dataclass_field_name(obj, _field: str) -> str:  # noqa: ANN001
    """Return the name of the field in the dataclass."""
    return repr(obj.__dataclass_fields__[_field].type)


def dataclass_field_type_generic(obj, _field: str):  # noqa: ANN001, ANN201
    """Return the type of the field in the dataclass generics."""
    return obj.__dataclass_fields__[_field].type.__args__[0]


class DosageUnitName(Enum):
    """Dosage unit of the drug."""

    mg = "mg"  # pylint: disable=invalid-name
    g = "g"  # pylint: disable=invalid-name
    ml = "ml"  # pylint: disable=invalid-name

    def as_toml(self) -> str:
        """Return the dosage unit as a string for toml serialization."""
        return self.value

    def __str__(self) -> str:
        return self.value


class TimeInterval(Enum):
    """Time interval of the drug."""

    day = "day"  # pylint: disable=invalid-name
    week = "week"  # pylint: disable=invalid-name
    month = "month"  # pylint: disable=invalid-name

    def as_toml(self) -> str:
        """Return the time interval as a string for toml serialization."""
        return self.value

    def __str__(self) -> str:
        return self.value

    def convert(self, to: Self) -> float | Literal[7] | Literal[30] | Literal[4] | Literal[1]:
        """Convert the time interval to another time interval."""
        """
        1  1/7 1/30
        7    1    4
        30 1/4    1
        """
        if self == TimeInterval.day:
            if to.value == "week":
                return 7
            if to.value == "month":
                return 30
        if self == TimeInterval.week:
            if to.value == "day":
                return 1 / 7
            if to.value == "month":
                return 4
        if self == TimeInterval.month:
            if to.value == "day":
                return 1 / 30
            if to.value == "week":
                return 1 / 4
        return 1


# TODO: Migrate to other module, not really util
@dataclass
class Concentration(AsDict):
    """Concentration of the drug."""

    unit: DosageUnitName | None
    time: TimeInterval | None

    def __post_init__(self):
        if self.unit is None:
            self.unit = DosageUnitName.g
        if self.time is None:
            self.time = TimeInterval.day

    def as_toml(self) -> str:
        """Return the concentration as a string for toml serialization."""
        return f"{self.unit} / {self.time}"

    def __str__(self) -> str:
        return f"{self.unit} / {self.time} "

    @staticmethod
    def from_toml(value: str) -> "Concentration":
        """Return the concentration from a string."""
        if value in ["Unknown", "None"]:
            return Concentration(None, None)
        parts = value.split(" / ")
        if len(parts) != 2:
            raise ValueError(f"Invalid concentration format: {value}")
        unit, time = parts
        return Concentration(DosageUnitName(unit), TimeInterval(time))


# TODO: Migrate to other module, not really util
@dataclass
class Dosage(AsDict):
    """Dosage of the drug."""

    concentration: Concentration
    amount: int

    def as_toml(self) -> str:
        """Return the dosage as a string for toml serialization."""
        return f"{self.amount} {self.concentration.as_toml()}"

    def __str__(self) -> str:
        return f"{self.amount} {self.concentration}"

    @staticmethod
    def from_toml(value: str) -> "Dosage":
        """Return the dosage from a string."""
        if value in ["Unknown", "None"]:
            return Dosage(Concentration(None, None), 0)
        amount, *concentration = value.split(" ")
        concentration = " ".join(concentration)
        return Dosage(Concentration.from_toml(concentration), int(amount))


# TODO: Migrate to other module, not really util
@dataclass
class Drug(AsDict):
    """Drug details."""

    name: Optional[str]
    dosage: Optional[Dosage]
    producer: Optional[str]

    def __post_init__(self):
        """Initialize default values if needed."""
        # Handle string input for the entire Drug object
        if isinstance(self.name, str) and self.dosage is None and self.producer is None:
            # If only name is provided as string, set it and use defaults for others
            pass
        elif self.name is None and self.dosage is None and self.producer is None:
            # Leave as is for empty drug
            pass

    def as_toml(self) -> tomlkit.items.InlineTable | bool:
        """Return the drug as a string for toml serialization."""
        table = tomlkit.inline_table()

        if self.dosage is not None:
            dosage_toml = self.dosage.as_toml()
        else:
            dosage_toml = None

        if self.name is not None:
            table["name"] = self.name
        if dosage_toml is not None:
            table["dosage"] = dosage_toml
        if self.producer is not None:
            table["producer"] = self.producer

        if self.name is None and self.dosage is None and self.producer is None:
            table.clear()

        return table

    def as_value_list(self) -> list[str]:
        """Return the drug as a list for toml serialization."""
        return [str(self.name), str(self.dosage), str(self.producer)]

    @staticmethod
    def from_toml(value: Union[tomlkit.items.InlineTable, bool, str, dict, None]) -> "Drug":
        """Return the drug from a string or table.

        Args:
            value: The value to convert, can be a string, bool, or InlineTable

        Returns:
            A Drug instance
        """
        # Handle None input
        if value is None:
            return Drug(None, None, None)

        # Handle string input (common in GUI forms)
        if isinstance(value, str):
            if value.lower() in ["unknown", "none", "", "false", "null"]:
                return Drug(None, None, None)
            # Try to parse as JSON
            elif value.startswith("{") and value.endswith("}"):
                try:
                    import json

                    parsed = json.loads(value.replace("'", '"'))
                    dosage_value = parsed.get("dosage")
                    if dosage_value is not None:
                        try:
                            dosage = Dosage.from_toml(dosage_value)
                        except Exception as e:
                            logging.warning(f"Failed to parse dosage '{dosage_value}': {e}")
                            dosage = None
                    else:
                        dosage = None

                    return Drug(
                        name=parsed.get("name"), dosage=dosage, producer=parsed.get("producer")
                    )
                except Exception as e:
                    logging.warning(
                        f"Failed to parse JSON-like string as Drug: {e}, value: {value}"
                    )
            # If it's just a string, treat it as the name
            return Drug(name=value, dosage=None, producer=None)

        # Handle boolean input
        elif isinstance(value, bool):
            if value is False:
                return Drug(None, None, None)
            # If it's True, we'll return a Drug with just an empty name to indicate it exists
            return Drug(name="", dosage=None, producer=None)

        # Handle empty tables or None
        elif hasattr(value, "keys") and len(list(value.keys())) == 0:
            return Drug(None, None, None)

        # Handle dictionaries (common from GUI)
        elif isinstance(value, dict):
            # Handle common QML pattern of wrapping value in a "value" key
            if "value" in value and isinstance(value["value"], (dict, str)):
                if isinstance(value["value"], str):
                    # If it's a string value, recursively parse it
                    if str(value["value"]).lower() in ["unknown", "none", "", "false", "null"]:
                        return Drug(None, None, None)
                    return Drug(name=value["value"], dosage=None, producer=None)
                else:
                    # If it's a dict, extract from that
                    return Drug.from_toml(value["value"])

            # Handle normal dictionary
            dosage_value = value.get("dosage", None)
            if dosage_value is None:
                dosage = None
            else:
                try:
                    # Handle case where dosage is a dict or needs string conversion
                    if isinstance(dosage_value, dict):
                        # Attempt to build dosage from parts
                        try:
                            concentration = Concentration(
                                unit=DosageUnitName(dosage_value.get("unit", "mg")),
                                time=TimeInterval(dosage_value.get("time", "day")),
                            )
                            dosage = Dosage(
                                concentration=concentration,
                                amount=int(dosage_value.get("amount", 0)),
                            )
                        except Exception:
                            dosage = None
                    else:
                        dosage = Dosage.from_toml(str(dosage_value))
                except Exception as e:
                    logging.warning(f"Failed to parse dosage '{dosage_value}': {e}")
                    dosage = None

            return Drug(
                name=value.get("name", None),
                dosage=dosage,
                producer=value.get("producer", None),
            )

        # Handle TOML inline tables
        else:
            try:
                dosage_value = value.get("dosage", None)
                if dosage_value is None:
                    dosage = None
                else:
                    try:
                        dosage = Dosage.from_toml(dosage_value)
                    except Exception as e:
                        logging.warning(f"Failed to parse dosage '{dosage_value}': {e}")
                        dosage = None

                return Drug(
                    name=value.get("name", None),
                    dosage=dosage,
                    producer=value.get("producer", None),
                )
            except Exception as e:
                logging.warning(f"Failed to parse drug value: {e}")
                return Drug(None, None, None)

    def convert_dosage(
        self, duration: Literal["day", "week", "month"] | TimeInterval
    ) -> int | float:
        """Convert the dosage to a different duration."""
        if isinstance(duration, str):
            duration = TimeInterval(duration)
        if (
            self.dosage is None
            or self.dosage.concentration is None
            or self.dosage.concentration.time is None
        ):
            return 0

        return self.dosage.amount * self.dosage.concentration.time.convert(duration)

    def __str__(self) -> str:
        return f"{self.name} {self.dosage} {self.producer}"


height_field_validator = range_validated_field(0, 300)
weight_field_validator = range_validated_field(0, 800)
bmi_field_validator = range_validated_field(10, 200)


def get_type_name(t: Union[type, UnionType]) -> str:
    """Return the name of the type or union type.

    Args:
        t: The type or union type to get the name of.

    Returns:
        The name of the type or union type as a string.
    """
    if hasattr(t, "__name__"):
        if hasattr(t, "__origin__") and hasattr(t, "__args__"):
            args = ", ".join(get_type_name(arg) for arg in t.__args__)
            return f"{t.__origin__.__name__}[{args}]"  # type: ignore
        return t.__name__  # type: ignore
    elif isinstance(t, UnionType):
        return " | ".join([get_type_name(x) for x in t.__args__])
    elif hasattr(t, "__module__") and hasattr(t, "__qualname__"):
        module = t.__module__
        qualname = t.__qualname__
        return f"{module}.{qualname}"
    return str(t)


# Define the primitive types
PrimitiveTypes = (int, float, str, bool, date)


def resolve_type(t: Union[type, UnionType]) -> str:
    """Recursively resolve the type until a primitive field is found.

    Args:
        t: The type or union type to resolve.

    Returns:
        The resolved type name as a string.
    """
    if get_origin(t) is not None:
        origin = get_origin(t)
        args = get_args(t)
        if origin and args:
            resolved_args = ", ".join(resolve_type(arg) for arg in args)
            return f"{origin.__name__}[{resolved_args}]"
    if t in PrimitiveTypes:
        return t.__name__
    if hasattr(t, "__args__"):
        return " | ".join(resolve_type(arg) for arg in t.__args__)
    if hasattr(t, "__module__") and hasattr(t, "__qualname__"):
        module = t.__module__
        qualname = t.__qualname__
        return f"{module}.{qualname}"
    return get_type_name(t)


def get_enum_values(t: Enum) -> list[str]:
    """Return the values of an enum type.

    Args:
        t: The enum type to get the values of.

    Returns:
        The values of the enum type as a list of strings.
    """
    return t.__class__._member_names_


def get_optional_type(field_type: Union[type, UnionType]) -> Union[type, None]:
    """Retrieve the type of the optional value even if it is set to None."""
    if get_origin(field_type) is Union:
        args = get_args(field_type)
        if len(args) == 2 and type(None) in args:
            return args[0] if args[1] is type(None) else args[1]
    return None


# Key mapping dictionaries for different data sources
HAZARD_RATIO_KEY_MAP = {
    "age": "age",
    "female_gender": "female",
    "bmi": "bmi",
    "nyha_stage": "nyha",
    "lvev": "lvef",
    "lvev_45": "lvef",
    "ischemic_etiology": "coronary_heart_disease",
    "systolic_blood_pressure": "blood_pressure",
    "heart_rate": None,  # Not available in parameters
    "diabetes_mellitus": "diabetes_mellitus",
    "atrial_fibrillation": "atrial_fibrillation",
    "hypertension": "arterial_hypertension",
    "sodium": "sodium",
    "copd": "chronic_lung_disease",
    "egfr": "egfr",
    "hemoglobin": "hemoglobin",
    "iron_deficiency": None,  # Not available in parameters
    "acei_arb": "ace_inhibitor",  # or angiotensin_receptor_blocker
    "beta_blocker": "beta_blocker",
    "statins": "statins",
    "loop_diuretics_dose_1": "diuretics",
    "loop_diuretics_dose_2": "diuretics",
    "spironolactone": "mineralocorticoid_receptor_antagonist",
    "crt": "cardiac_device_implantation",
    "icd": "cardiac_device_implantation",
    "cystatin_c": "cystatin_c",
    "hs_ctnt": "troponin_t_hs_ctnt",
    "st2": "st2",
    "nt_pro_bnp": "nt_probnp",
}

BCN_BIO_KEY_MAP = {
    "age": "age",
    "female": "female",
    "nyha": "nyha",
    "ejection fraction": "lvef",
    "furosemide": "diuretics",
    "furosemide dose 1": "diuretics",
    "furosemide dose 2": "diuretics",
    "furosemide dose 3": "diuretics",
    "statins": "statins",
    "sodium": "sodium",
    "egfr": "egfr",
    "hemoglobin": "hemoglobin",
    "acei/arb": "ace_inhibitor",  # or angiotensin_receptor_blocker
    "betablocker": "beta_blocker",
    "log hf duration": "time_since_first_event",
    "diabetes mellitus": "diabetes_mellitus",
    "hospitalization prev year": None,  # Derived from other data
    "mra": "mineralocorticoid_receptor_antagonist",
    "icd": "cardiac_device_implantation",
    "crt": "cardiac_device_implantation",
    "arni": "sacubitril_valsartan",
    "log ntprobnp": "nt_probnp",
    "log hsctnt": "troponin_t_hs_ctnt",
    "st2 div 10": "st2",
    "sglt2i": "sglt_inhibitor",
}

CLINICAL_DATA_KEY_MAP = {
    "age_years": "age",
    "female": "female",
    "lvef": "lvef",
    "egfr_ml_min": "egfr",
    "bmi": "bmi",
    "nyha_functional_class": "nyha",
    "hypertension": "arterial_hypertension",
    "diabetes_mellitus": "diabetes_mellitus",
    "atrial_fibrillation": "atrial_fibrillation",
    "sodium_mmol_l": "sodium",
    "hemoglobin_g_dl": "hemoglobin",
    "nt_probnp_ng_l": "nt_probnp",
    "hs_ctn_t_ng_l": "troponin_t_hs_ctnt",
    "hs_st2_ng_l": "st2",
}


def parameter_to_key_map(
    key: str, key_map: Literal["hazard_ratios", "bcn_bio", "clinical_data"]
) -> str | None:
    """Convert a parameter key to a resource key, for this we need to invert the keymaps."""

    def _invert(x: dict[str, str]) -> dict[str, str]:
        return {v: k for k, v in x.items()}

    match key_map:
        case "hazard_ratios":
            return _invert(HAZARD_RATIO_KEY_MAP).get(key)
        case "bcn_bio":
            return _invert(BCN_BIO_KEY_MAP).get(key)
        case "clinical_data":
            return _invert(CLINICAL_DATA_KEY_MAP).get(key)
        case _:
            raise ValueError(f"Unknown key map: {key_map}")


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
    key_map = {
        "hazard_ratios": HAZARD_RATIO_KEY_MAP,
        "bcn_bio": BCN_BIO_KEY_MAP,
        "clinical_data": CLINICAL_DATA_KEY_MAP,
    }
    return key_map.get(source, {}).get(key)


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
    from .patient import Sex

    if score_type == "chads_vasc":
        return {
            "congestive_heart_failure": params.get("heart_insufficiency", False),
            "arterial_hypertension": params.get("arterial_hypertension", False),
            "age": params.get("age", 0),
            "diabetes_mellitus": params.get("diabetes_mellitus", False),
            "stroke": params.get("stroke", False),
            "vascular_disease": any(
                [
                    params.get("coronary_heart_disease", False),
                    params.get("myokardial_infarction", False),
                    params.get("pavk", False),
                ]
            ),
            "sex": params.get("sex"),
        }
    elif score_type == "bcn_bio":
        diuretics = params.get("diuretics")
        furosemide_value = None
        if isinstance(diuretics, dict):
            furosemide_value = diuretics.get("furosemide_daily_dose") or diuretics.get(
                "furosemide_dose"
            )
            if furosemide_value is None:
                furosemide_value = diuretics.get("furosemide")
        else:
            furosemide_value = diuretics

        return {
            "age": params.get("age", 0),
            "female": params.get("sex") == Sex.Female,
            "nyha": params.get("heart_insufficiency", {}).get("nyha_stage", 1),
            "lvef": params.get("lvef", 0),
            "furosemide/torasemide": furosemide_value,
            "sodium": params.get("sodium", 0),
            "egfr": params.get("egfr", 0),
            "hemoglobin": params.get("hemoglobin", 0),
            "acei/arb": bool(
                params.get("ace_inhibitor") or params.get("angiotensin_receptor_blocker")
            ),
            "hf duration": params.get("time_since_first_event", 0),
            "diabetes mellitus": params.get("diabetes_mellitus", False),
            "no. hospitalizations": 0,  # Default value as not directly available
            "mra": bool(params.get("mineralocorticoid_receptor_antagonist")),
            "icd": bool(params.get("cardiac_device_implantation")),
            "crt": bool(params.get("cardiac_device_implantation")),
            "arni": bool(params.get("sacubitril_valsartan")),
            "sglt2i": bool(params.get("sglt_inhibitor")),
            "hospitalization prev year": params.get("previous_hf_hospitalization", 0),
            "ntprobnp": params.get("nt_probnp", 0),
            "hs_ctnt": params.get("troponin_t_hs_ctnt", 0),
            "st2": params.get("st2", 0),
            "model": params.get("bcn_bio_model"),
            "betablocker": bool(params.get("beta_blocker")),
            "statins": bool(params.get("statins")),
        }
    elif score_type == "smart":
        return {
            "age": params.get("age", 0),
            "male": params.get("sex") == Sex.Male,
            "smoking": params.get("smoking_status", False),
            "diabetes mellitus": params.get("diabetes_mellitus", False),
            "systolic bp": params.get("blood_pressure", {}).get("systolic", 0),
            "coronary heart disease": params.get("coronary_heart_disease", False),
            "cerebrovascular disease": bool(params.get("stroke") or params.get("tia")),
            "peripheral arterial disease": params.get("pavk", False),
            "abdominal aortic aneurysm": params.get("abdominal_aortic_aneurysm", False),
            "hf duration": params.get("time_since_first_event", 0),
            "hdl cholesterol": params.get("cholesterol", {}).get("hdl", 0),
            "total cholesterol": params.get("cholesterol", {}).get("total", 0),
            "egfr": params.get("egfr", 0),
            "hs-crp": params.get("hs_crp", 1),  # Default to 1 to avoid division by zero
            "antithrombotic": bool(params.get("antiplatelet_therapy")),
        }
    else:
        raise ValueError(f"Unknown score type: {score_type}")


def parse_radar_graph_config(graph_config: dict, parameter_data: dict) -> list[dict]:
    """Parse radar graph configuration and return normalized data.

    Args:
        graph_config: Graph configuration from JSON
        parameter_data: Data containing the parameter values

    Returns:
        List of dictionaries containing the graph data for each parameter
    """
    result = []
    range_config = graph_config.get("range", {})
    min_val = range_config.get("min", 0)
    max_val = range_config.get("max", 1)

    for param in graph_config.get("parameters", []):
        value = parameter_data.get(param)
        if value is not None:
            # Normalize value between min and max
            norm_value = (value - min_val) / (max_val - min_val)
            # Clamp between 0 and 1
            norm_value = max(0, min(1, norm_value))

            # Using a fixed median for now as it's not provided in the config
            median = (min_val + max_val) / 2
            norm_median = 0.5  # (median - min_val) / (max_val - min_val)

            result.append(
                {
                    "param": param,
                    "lowerValue": 0,
                    "upperValue": 1,
                    "currentValue": norm_value,
                    "medianValue": norm_median,
                    "actualLowerValue": min_val,
                    "actualUpperValue": max_val,
                    "actualCurrentValue": value,
                    "actualMedianValue": median,
                }
            )

    return result


class Matrix:
    """Matrix in row-major order."""

    _data: list[float]
    _rows: int
    _cols: int

    def __init__(self, data: list[float], rows: int, cols: int):
        assert len(data) == rows * cols
        self._data = data
        self._rows = rows
        self._cols = cols

    @staticmethod
    def from_dims(rows: int, cols: int) -> "Matrix":
        """Create a matrix with zeros of the given dimensions."""
        return Matrix([0] * (rows * cols), rows, cols)

    def __getitem__(self, key: tuple[int | slice, int | slice]) -> list[float] | float:
        row, col = key
        if isinstance(row, slice) or isinstance(col, slice):
            rows = range(*row.indices(self._rows)) if isinstance(row, slice) else [row]
            cols = range(*col.indices(self._cols)) if isinstance(col, slice) else [col]
            return [self._data[r * self._cols + c] for r in rows for c in cols]
        if not (0 <= row < self._rows) or not (0 <= col < self._cols):
            raise IndexError("Matrix index out of range")
        return self._data[row * self._cols + col]

    def __setitem__(self, key: tuple[int | slice, int | slice], value: float | list[float] | range):
        row, col = key
        if isinstance(value, range):
            value = list(value)
        if isinstance(row, slice) or isinstance(col, slice):
            rows = range(*row.indices(self._rows)) if isinstance(row, slice) else [row]
            cols = range(*col.indices(self._cols)) if isinstance(col, slice) else [col]
            if isinstance(value, list):
                assert len(value) == len(rows) * len(cols)
                for idx, (r, c) in enumerate((r, c) for r in rows for c in cols):
                    self._data[r * self._cols + c] = value[idx]
            else:
                for r in rows:
                    for c in cols:
                        self._data[r * self._cols + c] = value
        else:
            rows = [row]
            cols = [col]
            if isinstance(value, list):
                for idx, (r, c) in enumerate((r, c) for r in rows for c in cols):
                    self._data[r * self._cols + c] = value[idx]
            else:
                self._data[row * self._cols + col] = value

    def rows(self) -> int:
        """Return the number of rows in the matrix."""
        return self._rows

    def cols(self) -> int:
        """Return the number of columns in the matrix."""
        return self._cols

    def row(self, index: int) -> list[float]:
        """Return the indexed row of the matrix."""
        return self._data[index * self._cols : (index + 1) * self._cols]

    def col(self, index: int) -> list[float]:
        """Return the indexed column of the matrix."""
        return [self._data[i * self._cols + index] for i in range(self._rows)]

    def __str__(self) -> str:
        return "\n".join(str(self.row(i)) for i in range(self._rows))


def _word_distance(a: str, b: str) -> int:
    """Calculate the damerau-levenstein distance between two words."""
    D = Matrix.from_dims(len(a) + 1, len(b) + 1)
    D[0, 0] = 0
    D[0, 1:] = range(1, len(b) + 1)
    D[1:, 0] = range(1, len(a) + 1)

    for i in range(1, len(a) + 1):
        for j in range(1, len(b) + 1):
            cost = 0 if a[i - 1] == b[j - 1] else 1
            D[i, j] = min(
                D[i - 1, j] + 1,  # type: ignore
                D[i, j - 1] + 1,  # type: ignore
                D[i - 1, j - 1] + cost,  # type: ignore
            )
            if i > 1 and j > 1 and a[i - 1] == b[j - 2] and a[i - 2] == b[j - 1]:
                D[i, j] = min(D[i, j], D[i - 2, j - 2] + cost)  # type: ignore
    return D[len(a) - 1, len(b) - 1]  # type: ignore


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
    if best_n > 1:
        best_matches = []
    best_match = None
    best_score = float("inf")
    for item in db:
        score = _word_distance(input, item)
        if score < best_score:
            best_match = item
            best_score = score
        if best_n > 1:
            best_matches.append((item, score))  # type: ignore
    if best_n > 1:
        return sorted(best_matches, key=lambda x: x[1])[:best_n]  # type: ignore
    return best_match if best_score <= threshold else None


def get_bcn_bio_keys() -> list[str]:
    """Return the keys for the BCN-BIO score."""
    return list(BCN_BIO_KEY_MAP.keys())


def get_hazard_ratio_keys() -> list[str]:
    """Return the keys for the Hazard Ratios."""
    return list(HAZARD_RATIO_KEY_MAP.keys())


def get_clinical_data_keys() -> list[str]:
    """Return the keys for the clinical data."""
    return list(CLINICAL_DATA_KEY_MAP.keys())


def get_chads_vasc_keys() -> list[str]:
    """Return the keys for the CHADS-VASC score."""
    return [
        "congestive_heart_failure",
        "arterial_hypertension",
        "age",
        "diabetes_mellitus",
        "stroke",
        "vascular_disease",
        "age",
        "sex",
    ]


def get_smart_keys() -> list[str]:
    """Return the keys for the SMART score."""
    return [
        # TODO: Add the keys for the SMART score
    ]


def _is_newtype_instance(value, newtype) -> bool:
    # Check if newtype is a NewType by looking for __supertype__
    if hasattr(newtype, "__supertype__"):
        return isinstance(value, newtype.__supertype__)
    return False


def object_to_dict(obj: Any) -> "dict | str | int | float | bool | date | datetime | Dob | None":
    """Convert an object to a dictionary."""
    from .patient.medical_data.demographics import Dob

    if isinstance(obj, (int, float, str, bool, date, datetime, NoneType)):
        return obj
    if isinstance(obj, Enum):
        return obj.value
    if _is_newtype_instance(obj, Dob):
        return obj

    if isinstance(obj, list):
        return {str(i): object_to_dict(v) for i, v in enumerate(obj)}
    if isinstance(obj, dict):
        return {k: object_to_dict(v) for k, v in obj.items()}
    if isinstance(obj, object):
        return {k: object_to_dict(v) for k, v in obj.__dict__.items() if not k.startswith("_")}

    return {}


def convert_to_json_serializable(obj: object) -> object:
    """Convert an object to a JSON-serializable format.

    Args:
        obj: The object to convert

    Returns:
        A JSON-serializable version of the object
    """
    # TODO: Consider refactoring this function in a future system rework to:
    # 1. Use a more systematic approach with type dispatch
    # 2. Leverage tomlkit's built-in JSON compatibility more effectively
    # 3. Potentially use custom JSON encoders for better performance
    # 4. Add comprehensive type hints and validation

    from datetime import date, datetime

    from .patient.medical_data.demographics import Date as CustomDate

    # Handle tomlkit objects first (most common in our TOML-heavy application)
    if hasattr(obj, "unwrap") and callable(obj.unwrap):
        try:
            unwrapped = obj.unwrap()
            return convert_to_json_serializable(unwrapped)
        except Exception:
            # If unwrap fails, fall back to other methods
            pass

    # Handle collections
    if isinstance(obj, dict):
        return {key: convert_to_json_serializable(value) for key, value in obj.items()}
    elif isinstance(obj, list):
        return [convert_to_json_serializable(item) for item in obj]

    # Handle date/time objects
    elif isinstance(obj, (datetime, date)):
        return obj.isoformat()
    elif isinstance(obj, CustomDate):
        return obj.as_toml()  # Convert custom Date to string format

    # Handle objects with attributes
    elif hasattr(obj, "__dict__"):
        # For objects with attributes, convert to dict recursively
        return convert_to_json_serializable(obj.__dict__)

    # For basic types (str, int, float, bool, None), return as-is
    else:
        return obj


def get_default_locale_txt() -> str:
    """Get a fallback default locale for the application."""
    return "en_GB"


def get_system_locale() -> str:
    """Get the system locale in a format suitable for use in the application."""
    try:
        # First try the current locale setting
        lang = locale.getlocale()[0]
        # Fallback to default locale if current is not set
        if not lang:
            lang = locale.getdefaultlocale()[0]
        # Fallback to environment variables
        if not lang:
            lang = os.environ.get("LC_ALL") or os.environ.get("LANG")
        # Default if still missing
        if not lang:
            return get_default_locale_txt()
        # Strip encoding (e.g. ".UTF-8")
        lang = lang.split(".")[0]
        # Normalize separator
        return lang.replace("-", "_")
    except Exception:
        return get_default_locale_txt()


class AsHtml:
    """An object that can be converted to HTML."""

    def as_html(self) -> str:
        """Return the object as HTML."""
        raise NotImplementedError("as_html method not implemented")


class Section:
    """A section in the report."""

    title: str
    content: str


@dataclass
class MarkdownSection(Section, AsHtml):
    """A markdown section in the report."""

    title: str
    content: str

    def as_html(self) -> str:
        """Convert the markdown content to HTML."""
        html_content = f"<h2>{self.title}</h2>\n{self.content}\n"
        return html_content


@dataclass
class GraphSection(Section, AsHtml):
    """A graph section in the report."""

    title: str
    graph_data: dict

    def as_html(self) -> str:
        """Convert the graph data to an HTML representation."""
        # For simplicity, we'll just represent the graph data as a JSON string in a <pre> block

        html_content = f"<h2>{self.title}</h2>"
        "<pre>{json.dumps(self.graph_data, indent=2)}</pre>\n"
        return html_content


def create_report_html(sections: list[Any], patient: Any) -> str:
    """Create an HTML report from the given sections and patient data."""  #
    pass
