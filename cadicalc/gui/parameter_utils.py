"""Shared utility functions for parameter data retrieval.

This module provides utility functions for getting parameter information
that can be used across different GUI bridges (MainBridge, PatientDataModel, etc.).

TODO: Load from clinical_data.json when available instead of hardcoding fallbacks.
Since I do not know these values well enough, take them with a grain of salt.
However, these can always be adjusted in the GUI to fit better clinical data.
"""

import logging
from typing import Any, Optional

from .. import resource, translate
from ..patient import Patient


def get_parameter_info(
    keys: list[str],
    patient: Optional[Patient] = None,
    clinical_data: Optional[dict] = None,
) -> list[dict[str, Any]]:
    """Get parameter information for the given keys.

    Retrieves parameter data including actual patient values (if available),
    clinical data bounds, and normalized values for graph display.

    Args:
        keys: List of parameter keys to retrieve info for.
        patient: Optional Patient instance. If not provided, will attempt
                 to get from ResourceManager.
        clinical_data: Optional clinical data dictionary. If not provided,
                       will attempt to get from ResourceManager.

    Returns:
        List of dictionaries containing parameter information with:
        - param: Parameter key
        - paramDisplay: Translated display name
        - currentValue: Normalized value (0-1) for graph positioning
        - medianValue: Normalized median value (0-1)
        - lowerValue: Always 0 (normalized lower bound)
        - upperValue: Always 1 (normalized upper bound)
        - actualCurrentValue: Real patient value or median if no patient
        - actualMedianValue: Median value from clinical data
        - actualLowerValue: Lower bound from clinical data
        - actualUpperValue: Upper bound from clinical data
        - lowerBound: Same as actualLowerValue (for compatibility)
        - upperBound: Same as actualUpperValue (for compatibility)
        - isWithinBounds: Whether patient value is within bounds
        - unit: Unit of measurement
        - description: Parameter description
        - isPlaceholder: True if using fallback values (no patient loaded)
    """
    if not keys:
        return []

    # Get patient from ResourceManager if not provided
    if patient is None:
        try:
            patient = resource.ResourceManager.instance()["data/patient"]
        except (KeyError, AttributeError):
            patient = None

    # Get clinical data from ResourceManager if not provided
    if clinical_data is None:
        try:
            clinical_data = resource.ResourceManager.instance()["data/clinical_data"]
        except (KeyError, AttributeError):
            clinical_data = {}

    if clinical_data is None:
        clinical_data = {}

    result = []

    for key in keys:
        param_info = _get_single_parameter_info(key, patient, clinical_data)
        if param_info is not None:
            result.append(param_info)

    return result


def _get_single_parameter_info(
    key: str,
    patient: Optional[Patient],
    clinical_data: dict,
) -> Optional[dict[str, Any]]:
    """Get parameter info for a single key.

    Args:
        key: Parameter key
        patient: Patient instance (may be None)
        clinical_data: Clinical data dictionary

    Returns:
        Dictionary with parameter info, or None if key cannot be processed.
    """
    # Get bounds from clinical data
    key_data = clinical_data.get(key, {})

    # Handle different data structures in clinical_data.json
    if isinstance(key_data, dict):
        lower = key_data.get("min")
        upper = key_data.get("max")
        median = key_data.get("average", key_data.get("median"))
        unit = key_data.get("unit", "")
    elif isinstance(key_data, (int, float)):
        # Simple numeric value - use as median with default bounds
        lower = None
        upper = None
        median = key_data
        unit = ""
    else:
        # No valid data structure
        lower = None
        upper = None
        median = None
        unit = ""

    # Determine actual value
    actual_value = None
    is_placeholder = True

    if patient is not None:
        try:
            if key == "age":
                actual_value = patient.age()
            elif key == "age_years":
                actual_value = patient.age()
            else:
                actual_value = patient.translate_parameter(key)

            if actual_value is not None:
                is_placeholder = False
        except (AttributeError, KeyError, ValueError) as e:
            logging.debug("Could not get patient value for %s: %s", key, e)

    # If no patient value, use median as the display value
    if actual_value is None:
        if median is not None:
            actual_value = median
        elif lower is not None and upper is not None:
            actual_value = (lower + upper) / 2
        else:
            # Use fallback info
            fallback = _get_fallback_parameter_info(key)
            lower = fallback.get("lowerBound", 0)
            upper = fallback.get("upperBound", 100)
            median = (lower + upper) / 2
            actual_value = median
            unit = fallback.get("unit", "")

    # Ensure we have valid bounds
    if lower is None or upper is None:
        fallback = _get_fallback_parameter_info(key)
        if lower is None:
            lower = fallback.get("lowerBound", 0)
        if upper is None:
            upper = fallback.get("upperBound", 100)

    # Calculate median if not available
    if median is None:
        median = (lower + upper) / 2

    # Calculate normalized values
    range_val = upper - lower if upper != lower else 1
    normalized_value = (actual_value - lower) / range_val
    normalized_median = (median - lower) / range_val

    # Clamp normalized values to [0, 1]
    normalized_value = max(0, min(1, normalized_value))
    normalized_median = max(0, min(1, normalized_median))

    # Check if value is within bounds
    is_within_bounds = lower <= actual_value <= upper if actual_value is not None else True

    # Get translated display name
    try:
        param_display = translate.translate_text(f"k_{key}")
        if param_display == f"k_{key}":
            # No translation found, use key with underscores replaced
            param_display = key.replace("_", " ").title()
    except Exception:
        param_display = key.replace("_", " ").title()

    return {
        "param": key,
        "paramDisplay": param_display,
        "currentValue": normalized_value,
        "medianValue": normalized_median,
        "lowerValue": 0,
        "upperValue": 1,
        "actualCurrentValue": actual_value,
        "actualMedianValue": median,
        "actualLowerValue": lower,
        "actualUpperValue": upper,
        "lowerBound": lower,
        "upperBound": upper,
        "isWithinBounds": is_within_bounds,
        "unit": unit,
        "description": _get_parameter_description(key),
        "isPlaceholder": is_placeholder,
    }


def _get_fallback_parameter_info(key: str) -> dict[str, Any]:
    """Get fallback parameter info when clinical data is not available.

    This mirrors the QML getFallbackParameterInfo function for consistency.

    Args:
        key: Parameter key

    Returns:
        Dictionary with lowerBound, upperBound, unit, and description.
    """
    lower_key = key.lower()

    if "age" in lower_key:
        return {
            "lowerBound": 18,
            "upperBound": 120,
            "unit": "years",
            "description": "Patient age",
        }
    elif "bmi" in lower_key:
        return {
            "lowerBound": 15,
            "upperBound": 200,
            "unit": "kg/m²",
            "description": "Body Mass Index",
        }
    elif "egfr" in lower_key:
        return {
            "lowerBound": 15,
            "upperBound": 120,
            "unit": "mL/min/1.73m²",
            "description": "Estimated GFR",
        }
    elif "sodium" in lower_key:
        return {
            "lowerBound": 130,
            "upperBound": 145,
            "unit": "mmol/L",
            "description": "Serum sodium",
        }
    elif "nt_probnp" in lower_key or "ntprobnp" in lower_key:
        return {
            "lowerBound": 0,
            "upperBound": 5000,
            "unit": "ng/L",
            "description": "NT-proBNP",
        }
    elif "troponin" in lower_key or "ctn" in lower_key:
        return {
            "lowerBound": 0,
            "upperBound": 100,
            "unit": "ng/L",
            "description": "Troponin",
        }
    elif "st2" in lower_key:
        return {
            "lowerBound": 0,
            "upperBound": 200,
            "unit": "ng/L",
            "description": "ST2",
        }
    elif "systolic" in lower_key or "bp" in lower_key:
        return {
            "lowerBound": 90,
            "upperBound": 180,
            "unit": "mmHg",
            "description": "Blood pressure",
        }
    elif "hemoglobin" in lower_key or "hb" in lower_key:
        return {
            "lowerBound": 8,
            "upperBound": 18,
            "unit": "g/dL",
            "description": "Hemoglobin",
        }
    elif "lvef" in lower_key:
        return {
            "lowerBound": 10,
            "upperBound": 70,
            "unit": "%",
            "description": "Left Ventricular Ejection Fraction",
        }
    elif "hf_duration" in lower_key:
        return {
            "lowerBound": 0,
            "upperBound": 120,
            "unit": "months",
            "description": "Heart Failure Duration",
        }
    else:
        # Generic fallback
        return {
            "lowerBound": 0,
            "upperBound": 100,
            "unit": "",
            "description": "Parameter value",
        }


def _get_parameter_description(key: str) -> str:
    """Get a human-readable description for a parameter.

    Args:
        key: Parameter key

    Returns:
        Description string.
    """
    descriptions = {
        "age": "Patient age in years",
        "age_years": "Patient age in years",
        "bmi": "Body Mass Index (kg/m²)",
        "egfr_ml_min": "Estimated Glomerular Filtration Rate",
        "sodium_mmol_l": "Serum sodium concentration",
        "nt_probnp_ng_l": "N-terminal pro-brain natriuretic peptide",
        "hs_ctn_t_ng_l": "High-sensitivity cardiac troponin T",
        "hs_st2_ng_l": "Soluble ST2",
        "lvef": "Left Ventricular Ejection Fraction",
        "hf_duration": "Duration of heart failure",
        "hemoglobin_g_dl": "Hemoglobin concentration",
    }
    return descriptions.get(key, _get_fallback_parameter_info(key).get("description", ""))
