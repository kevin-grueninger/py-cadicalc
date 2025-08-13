"""GUI package for the cadicalc application.

This package contains all the GUI components of the cadicalc application, including:
- Bridges between Python and QML
- Models for data representation
- Utility functions for data conversion
"""

# Import all components to make them available through the gui package
from .convert import dict_to_data
from .core import Bridge
from .main_bridge import MainBridge, TopbarBridge
from .models import LogModel, PatientDataModel, ScoreBridge, TableModel, TableRowBridge
from .patient_creation import CreatePatientBridge, ValidatorBridge
from .score_manager import ScoreManagerBridge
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
    "ScoreManagerBridge",
    "Smart2Bridge",
    "SmartBridge",
    "TableModel",
    "TableRowBridge",
    "TopbarBridge",
    "TranslationBridge",
    "ValidatorBridge",
    "dict_to_data",
]
