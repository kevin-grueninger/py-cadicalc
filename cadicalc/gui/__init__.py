"""GUI package for the cadicalc application.

This package contains all the GUI components of the cadicalc application, including:
- Bridges between Python and QML
- Models for data representation
- Utility functions for data conversion
"""

# Import all components to make them available through the gui package
from .core import Bridge, _data_to_dict, _datetime_to_qt, _dict_to_data, _resolve_qt_type
from .main_bridge import MainBridge, TopbarBridge
from .models import LogModel, PatientDataModel, ScoreBridge, TableModel, TableRowBridge
from .patient_creation import CreatePatientBridge, ValidatorBridge
from .scores import BcnBioBridge, ChadsVascBridge, Smart2Bridge, SmartBridge
from .translation import TranslationBridge

# Export all public components
__all__ = [
    "BcnBioBridge",
    "Bridge",
    "ChadsVascBridge",
    "CreatePatientBridge",
    "LogModel",
    "MainBridge",
    "PatientDataModel",
    "ScoreBridge",
    "Smart2Bridge",
    "SmartBridge",
    "TableModel",
    "TableRowBridge",
    "TopbarBridge",
    "TranslationBridge",
    "ValidatorBridge",
    "_data_to_dict",
    "_datetime_to_qt",
    "_dict_to_data",
    "_resolve_qt_type",
]
