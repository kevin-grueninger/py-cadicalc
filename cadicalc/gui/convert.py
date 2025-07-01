"""Utilities for converting data between QML and Python."""

import logging
from datetime import date
from enum import Enum
from typing import Any, Dict, List, Optional, Type, TypeVar, Union, cast

from ..patient import (
    BloodPressure,
    Cholesterol,
    Diuretics,
    EmbolicVascularOcclusion,
    HeartInsufficiency,
    Statins,
)
from ..util import Drug

# Type definitions to improve type safety
T = TypeVar("T")
PrimitiveType = Union[str, bool, int, float]
DomainType = Union[
    Drug,
    BloodPressure,
    Cholesterol,
    Statins,
    Diuretics,
    EmbolicVascularOcclusion,
    HeartInsufficiency,
    date,
    Enum,
]
ConvertedType = Union[PrimitiveType, Dict[str, Any], List[Any], DomainType, None]
QMLDataType = Union[Dict[str, Any], PrimitiveType, None]


def dict_to_data(data: QMLDataType, expected_type: Optional[Type[T]] = None) -> ConvertedType:
    """Convert a dictionary from QML to the appropriate Python data type.

    Args:
        data: The data received from QML, could be a dict with qt_type or a primitive value
        expected_type: The expected Python type (optional)

    Returns:
        The converted Python value
    """
    # Handle primitive types and None directly
    if data is None:
        return None

    if isinstance(data, (str, bool, int, float)) and not isinstance(data, dict):
        return data

    # If data is a dict, process it based on its content
    if isinstance(data, dict):
        return _process_dict_data(data, expected_type)

    # If no conversion was possible, return None
    return None


def _process_dict_data(
    data: Dict[str, Any], expected_type: Optional[Type[T]] = None
) -> ConvertedType:
    """Process dictionary data based on its content and qt_type."""
    qt_type = data.get("qt_type")

    if qt_type is not None:
        assert isinstance(qt_type, str), "qt_type must be a string"

    # Handle value types
    if "value" in data:
        return _process_value_data(data, qt_type, expected_type)

    # Handle specialized domain types
    elif qt_type and qt_type in (
        "Drug",
        "BloodPressure",
        "Cholesterol",
        "Statins",
        "Diuretics",
        "EmbolicVascularOcclusion",
        "HeartInsufficiency",
    ):
        return _process_specialized_types(data, qt_type)

    # Handle dict types
    elif "dict" in data:
        return DictToData.handle_dict(data, qt_type)

    # Handle the case where a type is specified but no data is provided
    elif qt_type in ("int", "double", "string", "str", "bool", "Boolean", "date", "Enum"):
        # If it's a simple type with no value, return None
        return None

    # Handle plain dictionaries (no qt_type)
    else:
        return _handle_plain_dict(data, expected_type)


def _process_value_data(
    data: Dict[str, Any], qt_type: Optional[str], expected_type: Optional[Type[T]] = None
) -> ConvertedType:
    """Process data with a 'value' field."""
    # If value is not present in the data, return None
    if "value" not in data:
        return None

    if qt_type == "Enum":
        return DictToData.handle_enum(data, expected_type)
    elif qt_type == "date":
        return DictToData.handle_date(data)
    else:
        return DictToData.handle_value_types(data, qt_type)


def _process_specialized_types(data: Dict[str, Any], qt_type: str) -> ConvertedType:
    """Handle specialized domain type conversions."""
    type_handlers = {
        "Drug": DictToData.handle_drug,
        "BloodPressure": DictToData.handle_blood_pressure,
        "Cholesterol": DictToData.handle_cholesterol,
        "Statins": DictToData.handle_statins,
        "Diuretics": DictToData.handle_diuretics,
        "EmbolicVascularOcclusion": DictToData.handle_embolic_vascular_occlusion,
        "HeartInsufficiency": DictToData.handle_heart_insufficiency,
    }

    handler = type_handlers.get(qt_type)
    if handler:
        return handler(data)

    return None


def _handle_plain_dict(
    data: Dict[str, Any], expected_type: Optional[Type[T]] = None
) -> ConvertedType:
    """Handle a plain dictionary with no qt_type."""
    # Try to recursively convert all values in the dictionary
    converted_dict: Dict[str, Any] = {}
    for key, value in data.items():
        if key != "qt_type":  # Skip qt_type during conversion
            converted_dict[key] = dict_to_data(value, None)

    # If we have an expected type and it has from_toml, try to use it
    if expected_type and hasattr(expected_type, "from_toml"):
        try:
            # We know expected_type has from_toml method - use direct attribute access
            # and cast the result to the expected type with a type ignore
            result = expected_type.from_toml(converted_dict)  # type: ignore
            return cast(ConvertedType, result)
        except Exception as e:
            logging.warning(f"Failed to convert to {expected_type}: {e}")

    return converted_dict


class DictToData:
    """Utility class to convert dictionaries from QML to Python data types."""

    @staticmethod
    def handle_primitive(data: QMLDataType) -> Optional[PrimitiveType]:
        """Handle primitive data types."""
        if isinstance(data, (str, bool, int, float)) and not isinstance(data, dict):
            return data
        return None

    @staticmethod
    def handle_none(data: QMLDataType) -> Optional[QMLDataType]:
        """Handle None values."""
        if data is None:
            return None
        return data

    @staticmethod
    def _convert_int_value(value: Optional[Union[str, int, float, bool]]) -> int:
        """Convert a value to int with safe fallback."""
        if value is None or value == "":
            return 0

        try:
            # Handle various string formats if needed
            if isinstance(value, str) and value.lower().startswith(("0x", "0b", "0o")):
                # Try to parse hex, binary, or octal
                try:
                    if value.lower().startswith("0x"):
                        return int(value, 16)
                    elif value.lower().startswith("0b"):
                        return int(value, 2)
                    elif value.lower().startswith("0o"):
                        return int(value, 8)
                except ValueError:
                    pass
            return int(value)
        except (ValueError, TypeError):
            return 0

    @staticmethod
    def _convert_float_value(value: Optional[Union[str, int, float, bool]]) -> float:
        """Convert a value to float with safe fallback."""
        if value is None or value == "":
            return 0.0

        try:
            # Handle scientific notation and other formats
            if isinstance(value, str):
                # Special case for scientific notation, which float() can handle directly
                # but we make it explicit for clarity
                if "e" in value.lower() or "E" in value:
                    return float(value)
            return float(value)
        except (ValueError, TypeError):
            return 0.0

    @staticmethod
    def _convert_str_value(value: Optional[Union[str, int, float, bool]]) -> str:
        """Convert a value to string with safe fallback."""
        return str(value) if value is not None else ""

    @staticmethod
    def _convert_bool_value(value: Optional[Union[str, int, float, bool]]) -> bool:
        """Convert a value to boolean."""
        if value is None:
            return False

        # Handle special string values
        if isinstance(value, str):
            # Convert to lowercase for case-insensitive comparison
            lower_value = value.lower()
            if lower_value in ("false", "f", "no", "n", "0"):
                return False
            elif lower_value in ("true", "t", "yes", "y", "1"):
                return True

        # For non-string values, use standard bool() conversion
        return bool(value)

    @staticmethod
    def handle_value_types(data: Dict[str, Any], qt_type: Optional[str]) -> Optional[PrimitiveType]:
        """Handle simple value types."""
        if "value" not in data:
            return None

        value = data.get("value")

        # Return value directly if no qt_type
        if qt_type is None:
            if isinstance(value, (str, bool, int, float)):
                return value
            return None

        # Use conversion methods based on qt_type
        if qt_type == "int":
            return DictToData._convert_int_value(value)
        elif qt_type == "double":
            return DictToData._convert_float_value(value)
        elif qt_type in ("string", "str"):
            return DictToData._convert_str_value(value)
        elif qt_type in ("bool", "Boolean"):
            return DictToData._convert_bool_value(value)

        # For other types, return primitive value if it is one
        if isinstance(value, (str, bool, int, float)):
            return value
        return None

    @staticmethod
    def handle_enum(
        data: Dict[str, Any], expected_type: Optional[Type]
    ) -> Optional[Union[int, str, Enum]]:
        """Handle enum types."""
        if "value" not in data:
            return None

        enum_value = data.get("value")
        # Split long line to satisfy linter
        enum_type = getattr(expected_type, "__origin__", expected_type) if expected_type else None

        if enum_type is None:
            logging.warning("Enum type cannot be None")
            return None

        # Try to create an enum from the value
        try:
            return enum_type(enum_value)
        except (ValueError, TypeError) as e:
            logging.warning(f"Could not convert {enum_value} to {enum_type}")
            # Re-raise the original exception to ensure tests expecting ValueError work
            raise ValueError(f"Invalid enum value: {enum_value} for {enum_type}") from e

    @staticmethod
    def handle_date(data: Dict[str, Any]) -> Optional[date]:
        """Handle date type."""
        if "value" in data:
            try:
                date_str = data.get("value")
                assert date_str is not None, "Date value cannot be None"
                # Expected format is ISO: YYYY-MM-DD
                year, month, day = map(int, date_str.split("-"))
                return date(year, month, day)
            except Exception as e:
                logging.warning(f"Could not parse date: {e}")
                return None
        return None

    @staticmethod
    def handle_dict(
        data: Dict[str, Any], expected_type: Optional[Union[str, Type]]
    ) -> Dict[str, Any]:
        """Convert a dictionary to a Python data type."""
        if expected_type and hasattr(expected_type, "from_toml"):
            try:
                # Recursively convert nested dictionaries
                dict_data = data.get("dict", {})
                converted_dict = {}
                for key, value in dict_data.items():
                    if key != "qt_type":  # Skip qt_type during conversion
                        converted_dict[key] = dict_to_data(value, None)
                # We've verified the method exists, directly call it
                return expected_type.from_toml(converted_dict)  # type: ignore
            except Exception as e:
                logging.error(f"Failed to convert to {expected_type}: {e}")
                return {}
        else:  # Recursively convert nested dictionaries and return the
            # dictionary for further processing
            dict_data = data.get("dict", {})
            converted_dict = {}
            for key, value in dict_data.items():
                if key != "qt_type":  # Skip qt_type during conversion
                    converted_dict[key] = dict_to_data(value, None)
            return converted_dict

    @staticmethod
    def handle_drug(data: Dict[str, Any]) -> Drug:
        """Convert a dictionary to a Drug object."""
        d_name = data.get("name")
        d_dosage = data.get("dosage")
        d_producer = data.get("producer")

        # Extract primitive values with casting to ensure correct types
        name_value = dict_to_data(d_name) if d_name is not None else None
        dosage_value = dict_to_data(d_dosage) if d_dosage is not None else None
        producer_value = dict_to_data(d_producer) if d_producer is not None else None

        # Ensure the extracted values match the expected types
        name = str(name_value) if name_value is not None else None
        # For dosage, we just pass it through as it might be a complex type
        producer = str(producer_value) if producer_value is not None else None

        return Drug(
            name=name,
            dosage=dosage_value,  # type: ignore
            producer=producer,
        )

    @staticmethod
    def handle_diuretics(data: Dict[str, Any]) -> Diuretics:
        """Convert a dictionary to a Diuretics object."""
        loop_value = dict_to_data(data.get("loop_diuretics", False))
        torasemide_value = dict_to_data(data.get("torasemide"), None)
        furosemide_value = dict_to_data(data.get("furosemide"), None)
        thiazide_value = dict_to_data(data.get("thiazide_diuretics"), None)

        # Convert to proper types with safe casting
        loop_diuretics = bool(loop_value) if loop_value is not None else False

        # Create default Drug objects for None values
        torasemide = (
            torasemide_value if isinstance(torasemide_value, Drug) else Drug(None, None, None)
        )
        furosemide = (
            furosemide_value if isinstance(furosemide_value, Drug) else Drug(None, None, None)
        )
        thiazide_diuretics = (
            thiazide_value if isinstance(thiazide_value, Drug) else Drug(None, None, None)
        )

        return Diuretics(
            loop_diuretics=loop_diuretics,
            torasemide=torasemide,
            furosemide=furosemide,
            thiazide_diuretics=thiazide_diuretics,
        )

    @staticmethod
    def handle_cholesterol(data: Dict[str, Any]) -> Cholesterol:
        """Convert a dictionary to a Cholesterol object."""
        dict_data = data.get("dict", {})

        # Ensure dict_data is a dict to handle None and invalid types
        if not isinstance(dict_data, dict):
            dict_data = {}

        # Extract values using the helper method to handle both direct values and
        # nested objects with value property
        total = dict_data.get("total", 0)
        hdl = dict_data.get("hdl", 0)
        ldl = dict_data.get("ldl", 0)

        return Cholesterol(
            total=DictToData._extract_int_value(total),
            hdl=DictToData._extract_int_value(hdl),
            ldl=DictToData._extract_int_value(ldl),
        )

    @staticmethod
    def handle_statins(data: Dict[str, Any]) -> Statins:
        """Convert a dictionary to a dictionary of statins."""
        dict_data = data.get("dict", {})

        # Ensure dict_data is a dict to handle None and invalid types
        if not isinstance(dict_data, dict):
            dict_data = {}

        return Statins(
            fluvastatin=bool(dict_data.get("fluvastatin", False)),
            pravastatin=bool(dict_data.get("pravastatin", False)),
            simvastatin=bool(dict_data.get("simvastatin", False)),
            atorvastatin=bool(dict_data.get("atorvastatin", False)),
            lovastatin=bool(dict_data.get("lovastatin", False)),
            rosuvastatin=bool(dict_data.get("rosuvastatin", False)),
        )

    @staticmethod
    def _extract_int_value(
        data: Union[Dict[str, Any], int, float, str, bool, None], default: int = 0
    ) -> int:
        """Extract an integer value from various data formats."""
        if data is None:
            return default

        # Special case for boolean values as per test expectations
        if isinstance(data, bool):
            return 0

        # Handle the case where data is a dict with a value property
        if isinstance(data, dict) and "value" in data:
            value = data.get("value")
            if value is None:
                return default
            # Special case for boolean values inside dictionaries
            if isinstance(value, bool):
                return 0
            try:
                return int(value)
            except (ValueError, TypeError):
                logging.warning(f"Could not convert value {value} to int")
                return default

        # Handle direct value
        if not isinstance(data, dict):  # Skip dict case to satisfy the type checker
            try:
                return int(data)
            except (ValueError, TypeError):
                logging.warning(f"Could not convert value {data} to int")

        return default

    @staticmethod
    def _extract_float_value(
        data: Union[Dict[str, Any], int, float, str, bool, None], default: float = 0.0
    ) -> float:
        """Extract a float value from various data formats."""
        if data is None:
            return default

        # Special case for boolean values as per test expectations
        if isinstance(data, bool):
            return 0.0

        # Handle the case where data is a dict with a value property
        if isinstance(data, dict) and "value" in data:
            value = data.get("value")
            if value is None:
                return default
            # Special case for boolean values inside dictionaries
            if isinstance(value, bool):
                return 0.0
            try:
                return float(value)
            except (ValueError, TypeError):
                logging.warning(f"Could not convert value {value} to float")
                return default

        # Handle direct value
        if not isinstance(data, dict):  # Skip dict case to satisfy the type checker
            try:
                return float(data)
            except (ValueError, TypeError):
                logging.warning(f"Could not convert value {data} to float")

        return default

    @staticmethod
    def handle_blood_pressure(data: Dict[str, Any]) -> BloodPressure:
        """Convert a dictionary to a BloodPressure object."""
        dict_data = data.get("dict", {})

        # Ensure dict_data is a dict to handle None and invalid types
        if not isinstance(dict_data, dict):
            dict_data = {}

        # Handle both the old and new structures for systolic and diastolic values
        systolic = dict_data.get("systolic", 0)
        diastolic = dict_data.get("diastolic", 0)

        return BloodPressure(
            systolic=DictToData._extract_int_value(systolic),
            diastolic=DictToData._extract_int_value(diastolic),
        )

    @staticmethod
    def handle_embolic_vascular_occlusion(data: Dict[str, Any]) -> EmbolicVascularOcclusion:
        """Convert a dictionary to an EmbolicVascularOcclusion object."""
        peripheral_value = dict_to_data(data.get("peripheral", False))
        cerebro_value = dict_to_data(data.get("cerebro_vascular", False))

        # Ensure boolean values with safe casting
        peripheral = bool(peripheral_value) if peripheral_value is not None else False
        cerebro_vascular = bool(cerebro_value) if cerebro_value is not None else False

        return EmbolicVascularOcclusion(
            peripheral=peripheral,
            cerebro_vascular=cerebro_vascular,
        )

    @staticmethod
    def handle_heart_insufficiency(data: Dict[str, Any]) -> HeartInsufficiency:
        """Convert a dictionary to a HeartInsufficiency object."""
        # Handle first_diagnosis date conversion
        first_diagnosis = data.get("first_diagnosis")
        if first_diagnosis and isinstance(first_diagnosis, str):
            try:
                year, month, day = map(int, first_diagnosis.split("-"))
                first_diagnosis = date(year, month, day)
            except Exception:
                first_diagnosis = date.today()  # Default to today if parsing fails
        elif first_diagnosis is None:
            first_diagnosis = date.today()  # Default to today if None

        # Handle nyha_stage
        nyha_stage = data.get("nyha_stage")
        if nyha_stage is not None:
            # Convert integer to enum
            nyha_stage = HeartInsufficiency.NyhaStage(nyha_stage)
        else:
            nyha_stage = HeartInsufficiency.NyhaStage.StageI  # Default to Stage I

        # Handle treatment_in_hospital with safe type casting
        treatment_value = dict_to_data(data.get("treatment_in_hospital"))
        treatment_in_hospital = bool(treatment_value) if treatment_value is not None else None

        return HeartInsufficiency(
            first_diagnosis=first_diagnosis,
            treatment_in_hospital=treatment_in_hospital,
            nyha_stage=nyha_stage,
        )
