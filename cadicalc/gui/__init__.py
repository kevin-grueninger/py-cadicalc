"""GUI package for the cadicalc application.

This package contains all the GUI components of the cadicalc application, including:
- Bridges between Python and QML
- Models for data representation
- Utility functions for data conversion
"""

# Import all components to make them available through the gui package
from .core import Bridge, _data_to_dict, _dict_to_data, _resolve_qt_type, _datetime_to_qt
from .main_bridge import MainBridge, TopbarBridge
from .models import PatientDataModel, TableModel, LogModel, TableRowBridge, ScoreBridge
from .scores import ChadsVascBridge, BcnBioBridge, SmartBridge, Smart2Bridge
from .translation import TranslationBridge
from .patient_creation import CreatePatientBridge, ValidatorBridge

# Export all public components
__all__ = [
    'Bridge',
    'MainBridge',
    'TopbarBridge',
    'PatientDataModel',
    'TableModel',
    'LogModel',
    'TableRowBridge',
    'ChadsVascBridge',
    'BcnBioBridge',
    'SmartBridge',
    'Smart2Bridge',
    'ScoreBridge',
    'TranslationBridge',
    'CreatePatientBridge',
    'ValidatorBridge',
    '_data_to_dict',
    '_dict_to_data',
    '_resolve_qt_type',
    '_datetime_to_qt',
]
