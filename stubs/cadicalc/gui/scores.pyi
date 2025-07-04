from PySide6.QtCore import QObject

from .. import logic as logic
from ..patient import Patient as Patient
from .core import Bridge as Bridge

class ChadsVascBridge(Bridge, QObject):
    """The bridge for the CHA₂DS₂-VASc score."""
    def calculateScore(self, patient: Patient) -> None:
        """Calculate the CHA₂DS₂-VASc score."""

class BcnBioBridge(Bridge, QObject):
    """The bridge for the BCN-BIO score."""
    def calculateScore(self, patient: Patient) -> None:
        """Calculate the BCN-BIO score."""

class SmartBridge(Bridge, QObject):
    """The bridge for the SMART score."""
    def calculateScore(self, patient: Patient) -> None:
        """Calculate the SMART score."""

class Smart2Bridge(Bridge, QObject):
    """The bridge for the SMART-2 score."""
    def calculateScore(self, patient: Patient) -> None:
        """Calculate the SMART-2 score."""
