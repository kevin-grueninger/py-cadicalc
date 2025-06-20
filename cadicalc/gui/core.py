"""Core GUI components and utilities.

This module contains the base Bridge class and utility functions for data conversion.
"""

import logging
import sys
from datetime import date, datetime
from enum import Enum
from pathlib import Path
from typing import Any, Optional, Type, Union, get_args, get_origin

import aenum
from PySide6.QtCore import (
    QDate,
    QDateTime,
    QTime,
)

from .. import util
from ..country import Region
from ..patient import Dob
from ..patient.medical_data.demographics import Date
from ..util import (
    AsDict,
    SimpleTableType,
)

# package root dir of cadicalc
# we ignore the type here because we know that the module is always imported from the package
_GUI_RESOURCE_ROOT = Path(sys.modules["cadicalc"].__file__).parent.parent / "resources" / "gui"  # type: ignore


class Bridge:
    """Base class for all bridges."""

    pass


def _resolve_qt_type(data: Any) -> str:  # noqa: ANN401
    """Resolve the name of the data's class to be referenced in the QML."""
    return data.__class__.__name__


def _handle_enum(data: Union[Enum, aenum.Enum]) -> dict[str, Any]:  # type: ignore # trust me
    """Handle Enum and aenum.Enum types."""
    if isinstance(data, Region):

        def _replace(v: str) -> str:
            return v.replace("_", " ")

        variants = [_replace(v) for v in util.get_enum_values(data)]
        return {
            "value": _replace(data.value),
            "qt_type": "Enum",
            "variants": variants,
        }

    return {
        "value": data.value,
        "qt_type": "Enum",
        "variants": util.get_enum_values(data),
    }


def _handle_date(data: Union[date, Dob, Date]) -> dict[str, Any]:
    """Handle date and Dob types."""
    return {
        "value": {
            "day": data.day,
            "month": data.month,
            "year": data.year,
        },
        "qt_type": "date",
    }


def _handle_dict(data: dict, origin: str) -> dict[str, Any]:
    """Handle dictionary types."""
    # Handle empty dict
    if not data:
        return {"qt_type": "dict", "dict": {}, "origin": origin}

    # Build a dictionary of converted values
    result = {}
    for key, value in data.items():
        result[key] = _data_to_dict(value, key)

    return {"qt_type": "dict", "dict": result, "origin": origin}


def _handle_as_dict(data: AsDict, origin: str) -> dict[str, Any]:
    """Handle AsDict types."""
    # Get the data as a dict
    data_dict = data.as_dict()
    # Build a dictionary of converted values
    result = {}
    for key, value in data_dict.items():
        result[key] = _data_to_dict(value, key)

    return {"qt_type": _resolve_qt_type(data), "dict": result, "origin": origin}


def _data_to_dict(data: Any, name: str, type_hint: Optional[Type] = None) -> dict[str, Any]:  # noqa: ANN401
    """Convert data to a dictionary for use in QML."""
    # Get the type of data
    if data is None:
        if type_hint is not None:
            return {"value": None, "qt_type": type_hint.__name__}
        return {"value": None, "qt_type": "NoneType"}

    # Handle primitive types
    if isinstance(data, (str, int, float, bool)):
        return {"value": data, "qt_type": _resolve_qt_type(data)}

    # Handle enum types
    if isinstance(data, (Enum, aenum.Enum)):  # type: ignore
        return _handle_enum(data)

    # Handle date types
    if isinstance(data, (date, Date)):
        return _handle_date(data)

    # Handle list types
    if isinstance(data, list):
        if not data:
            return {"value": [], "qt_type": "list"}
        if isinstance(data[0], SimpleTableType):
            return {"value": data, "qt_type": "list"}
        return {"value": [_data_to_dict(item, name) for item in data], "qt_type": "dict_list"}

    # Handle dictionary types
    if isinstance(data, dict):
        return _handle_dict(data, name)

    # Handle AsDict types
    if isinstance(data, AsDict):
        return _handle_as_dict(data, name)

    if hasattr(data, "as_value_list") and callable(data.as_value_list):
        return {"value": data.as_value_list(), "qt_type": "list"}

    # Handle complex types with annotations
    type_hint = type_hint or type(data)
    if hasattr(type_hint, "__annotations__"):
        result = {}
        annotations = type_hint.__annotations__
        for field, _type in annotations.items():
            if hasattr(data, field):
                try:
                    field_value = getattr(data, field)
                    if field_value is not None:
                        try:
                            if get_origin(_type) is Union:
                                for arg in get_args(_type):
                                    try:
                                        result[field] = _data_to_dict(field_value, field, arg)
                                        break
                                    except (ValueError, AttributeError):
                                        pass
                            else:
                                result[field] = _data_to_dict(field_value, field, _type)
                        except (ValueError, AttributeError):
                            continue
                except AttributeError:
                    continue
        return {"qt_type": "dict", "dict": result, "origin": name}

    # Fallback, try to convert to string
    try:
        return {"value": str(data), "qt_type": "str"}
    except (ValueError, AttributeError):
        return {"value": None, "qt_type": "NoneType"}


def _datetime_to_qt(date: datetime) -> QDateTime:
    return QDateTime(
        QDate(date.year, date.month, date.day),
        QTime(date.hour, date.minute, date.second, date.microsecond // 1000),
    )


def _dict_to_data(
    data: dict | str | bool | int | float, expected_type: Optional[Type] = None
) -> Any:
    """Convert a dictionary from QML to the appropriate Python data type.

    Args:
        data: The data received from QML, could be a dict with qt_type or a primitive value
        expected_type: The expected Python type (optional)

    Returns:
        The converted Python value
    """
    # Handle primitive types directly
    if isinstance(data, (str, bool, int, float)) and not isinstance(data, dict):
        return data

    # Handle None values
    if data is None:
        return None

    # If data is a dict, extract the value based on qt_type
    if isinstance(data, dict):
        qt_type = data.get("qt_type")

        # Handle simple value types
        if "value" in data:
            value = data.get("value")

            # Convert based on qt_type
            if qt_type == "int":
                return int(value) if value not in (None, "") else 0
            elif qt_type == "double":
                return float(value) if value not in (None, "") else 0.0
            elif qt_type in ("string", "str"):
                return str(value) if value is not None else ""
            elif qt_type == "bool" or qt_type == "Boolean":
                return bool(value)
            else:
                return value

        # Handle enum types
        elif qt_type == "Enum" and "value" in data:
            enum_value = data.get("value")
            enum_type = getattr(expected_type, "__origin__", expected_type)

            try:
                # Try to create an enum from the value
                assert enum_type is not None, "Enum type cannot be None"
                return enum_type(enum_value)
            except (ValueError, TypeError):
                logging.warning(f"Could not convert {enum_value} to {enum_type}")
                return None

        # Handle date type
        elif qt_type == "date" and "value" in data:
            try:
                from datetime import date

                date_str = data.get("value")
                assert date_str is not None, "Date value cannot be None"
                # Expected format is ISO: YYYY-MM-DD
                year, month, day = map(int, date_str.split("-"))
                return date(year, month, day)
            except Exception as e:
                logging.warning(f"Could not parse date: {e}")
                return None  # Handle dict/complex types
        elif "dict" in data:
            # If there's an explicit conversion method for the expected type, use it
            if expected_type and hasattr(expected_type, "from_toml"):
                try:
                    # Recursively convert nested dictionaries
                    dict_data = data.get("dict", {})
                    converted_dict = {}
                    for key, value in dict_data.items():
                        if key != "qt_type":  # Skip qt_type during conversion
                            converted_dict[key] = _dict_to_data(value, None)
                    return expected_type.from_toml(converted_dict)
                except Exception as e:
                    logging.error(f"Failed to convert to {expected_type}: {e}")
                    return None
            else:  # Recursively convert nested dictionaries and return the
                # dictionary for further processing
                dict_data = data.get("dict", {})
                converted_dict = {}
                for key, value in dict_data.items():
                    if key != "qt_type":  # Skip qt_type during conversion
                        converted_dict[key] = _dict_to_data(value, None)
                return converted_dict

        # Handle cases where we have a plain dictionary with QML-formatted values
        # This happens when data comes directly from QML without a top-level qt_type
        elif not qt_type:
            # Try to recursively convert all values in the dictionary
            converted_dict = {}
            for key, value in data.items():
                if key != "qt_type":  # Skip qt_type during conversion
                    converted_dict[key] = _dict_to_data(value, None)

            # If we have an expected type and it has from_toml, try to use it
            if expected_type and hasattr(expected_type, "from_toml"):
                try:
                    return expected_type.from_toml(converted_dict)
                except Exception as e:
                    logging.warning(f"Failed to convert to {expected_type}: {e}")
                    return converted_dict

            return converted_dict  # Handle specialized types with their own conversion logic
        elif qt_type == "Drug":
            from .. import util

            # For Drug, the data fields are directly in the dict, not nested in a 'dict' key
            return util.Drug(
                name=_dict_to_data(data.get("name")) if data.get("name") is not None else None,
                dosage=_dict_to_data(data.get("dosage"))
                if data.get("dosage") is not None
                else None,
                producer=_dict_to_data(data.get("producer"))
                if data.get("producer") is not None
                else None,
            )

        elif qt_type == "BloodPressure":
            from ..patient import BloodPressure

            dict_data = data.get("dict", {})
            return BloodPressure(
                systolic=int(dict_data.get("systolic", 0)),
                diastolic=int(dict_data.get("diastolic", 0)),
            )

        elif qt_type == "Cholesterol":
            from ..patient import Cholesterol

            dict_data = data.get("dict", {})
            return Cholesterol(
                total=int(dict_data.get("total", 0)),
                hdl=int(dict_data.get("hdl", 0)),
                ldl=int(dict_data.get("ldl", 0)),
            )

        elif qt_type == "Statins":
            from ..patient import Statins

            dict_data = data.get("dict", {})
            return Statins(
                fluvastatin=bool(dict_data.get("fluvastatin", False)),
                pravastatin=bool(dict_data.get("pravastatin", False)),
                simvastatin=bool(dict_data.get("simvastatin", False)),
                atorvastatin=bool(dict_data.get("atorvastatin", False)),
                lovastatin=bool(dict_data.get("lovastatin", False)),
                rosuvastatin=bool(dict_data.get("rosuvastatin", False)),
            )
        # TODO, these cases are never hit
        elif qt_type == "Diuretics":
            from ..patient import (
                Diuretics,  # For Diuretics, the data fields are directly in the dict
            )

            return Diuretics(
                loop_diuretics=_dict_to_data(data.get("loop_diuretics", False)),
                torasemide=_dict_to_data(data.get("torasemide"))
                if data.get("torasemide") is not None
                else None,
                furosemide=_dict_to_data(data.get("furosemide"))
                if data.get("furosemide") is not None
                else None,
                thiazide_diuretics=_dict_to_data(data.get("thiazide_diuretics"))
                if data.get("thiazide_diuretics") is not None
                else None,
            )

        elif qt_type == "EmbolicVascularOcclusion":
            from ..patient import EmbolicVascularOcclusion

            # For EmbolicVascularOcclusion, the data fields are directly in the dict
            return EmbolicVascularOcclusion(
                peripheral=_dict_to_data(data.get("peripheral", False)),
                cerebro_vascular=_dict_to_data(data.get("cerebro_vascular", False)),
            )

        elif qt_type == "HeartInsufficiency":
            from datetime import date as date_type

            from ..patient import HeartInsufficiency

            # For HeartInsufficiency, the data fields are directly in the dict
            # Handle first_diagnosis date conversion
            first_diagnosis = data.get("first_diagnosis")
            if first_diagnosis and isinstance(first_diagnosis, str):
                try:
                    year, month, day = map(int, first_diagnosis.split("-"))
                    first_diagnosis = date_type(year, month, day)
                except Exception:
                    first_diagnosis = date_type.today()  # Default to today if parsing fails
            elif first_diagnosis is None:
                first_diagnosis = date_type.today()  # Default to today if None

            # Handle nyha_stage
            nyha_stage = data.get("nyha_stage")
            if nyha_stage is not None:
                # Convert integer to enum
                nyha_stage = HeartInsufficiency.NyhaStage(nyha_stage)
            else:
                nyha_stage = HeartInsufficiency.NyhaStage.StageI  # Default to Stage I

            return HeartInsufficiency(
                first_diagnosis=first_diagnosis,
                treatment_in_hospital=_dict_to_data(data.get("treatment_in_hospital"))
                if data.get("treatment_in_hospital") is not None
                else None,
                nyha_stage=nyha_stage,
            )

    # If no conversion was possible, return None
    return None
