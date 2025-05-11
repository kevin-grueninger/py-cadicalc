"""Medical data package for the cadicalc application.

This package contains all medical data related classes including:
- Basic medical measurements (BloodPressure, Cholesterol, Height, Weight)
- Medications (AntiplateletTherapy, Diuretics, Statins, Ezetimibe)
- Medical conditions (HeartInsufficiency, EmbolicVascularOcclusion)
- Demographics (Sex, Ethnicity, SmokingStatus, Dob)
"""

# Import and re-export all components
from .basic import BloodPressure, Cholesterol, Height, Weight
from .conditions import EmbolicVascularOcclusion, HeartInsufficiency
from .demographics import Dob, Ethnicity, Sex, SmokingStatus
from .medications import AntiplateletTherapy, Diuretics, Ezetimibe, Statins

__all__ = [
    # Basic medical data
    "BloodPressure",
    "Cholesterol",
    "Height",
    "Weight",
    # Medications
    "AntiplateletTherapy",
    "Diuretics",
    "Statins",
    "Ezetimibe",
    # Conditions
    "HeartInsufficiency",
    "EmbolicVascularOcclusion",
    # Demographics
    "Sex",
    "Ethnicity",
    "SmokingStatus",
    "Dob",
]
