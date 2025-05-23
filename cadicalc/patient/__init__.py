"""Patient package for the cadicalc application.

This package contains all the patient-related components including:
- Patient core class
- Parameters
- Medical data components
"""

# Re-export the Patient class
from .core import Patient

# Re-export all medical data components
from .medical_data import (
    # Medications
    AntiplateletTherapy,
    # Basic
    BloodPressure,
    Cholesterol,
    Diuretics,
    Dob,
    EmbolicVascularOcclusion,
    Ethnicity,
    Ezetimibe,
    # Conditions
    HeartInsufficiency,
    Height,
    # Demographics
    Sex,
    SmokingStatus,
    Statins,
    Weight,
)

# Re-export Parameters
from .parameters import Parameters

__all__ = [
    # Medications
    "AntiplateletTherapy",
    # Basic medical data
    "BloodPressure",
    "Cholesterol",
    "Diuretics",
    "Dob",
    "EmbolicVascularOcclusion",
    "Ethnicity",
    "Ezetimibe",
    # Conditions
    "HeartInsufficiency",
    "Height",
    # Parameters
    "Parameters",
    # Core
    "Patient",
    # Demographics
    "Sex",
    "SmokingStatus",
    "Statins",
    "Weight",
]
