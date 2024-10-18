import cadicalc.patient
from PySide6.QtCore import QObject
from _typeshed import Incomplete
from enum import Enum

class ComponentKey(Enum):
    """The keys for the resource manager."""
    MAIN: Incomplete
    TOPBAR: Incomplete
    FILE: Incomplete
    TABLE: Incomplete

class MainBridge(QObject):
    """The main window of the program."""
    def open_file_dialog(self) -> None:
        """Open the file dialog."""
    def save_file(self) -> None:
        """Save the file or open the save dialog."""
    def load_file(self) -> None:
        """Open the file dialog to load a file."""
    def create_file(self) -> None:
        """Open a dialog to create a new file."""
    def close_file(self) -> None:
        """Close the active file and clear the data, returning to a blank project."""
    def print_file(self) -> None:
        """Print the file using the system's print dialog."""
    def exit(self) -> None:
        """Clean up and exit the program."""

class TopbarBridge(QObject):
    """The programs header containing the menu bar and status displays."""
    def open_profile(self) -> None:
        """Open the profile of the patient."""

class TableRowBridge(QObject):
    """The bridge for the table row containing the patient's test data."""
    def name(self) -> str:
        """The name of the test."""
    def value(self) -> str:
        """The value of the test."""

class PatientInfo(QObject):
    """The patient information model."""
    patient: Incomplete
    def __init__(self, patient: cadicalc.patient.patient.Patient, parent: QObject | None = None) -> None:
        """Initialize the patient information model."""
    def name(self) -> str:
        """The name of the patient."""

class ChadsVascBridge(QObject):
    """The bridge for the CHA₂DS₂-VASc score."""
    def calculateScore(self, patient: cadicalc.patient.patient.Patient) -> None:
        """Calculate the CHA₂DS₂-VASc score."""

class BcnBioBridge(QObject):
    """The bridge for the BCN-BIO score."""
    def calculateScore(self, patient: cadicalc.patient.patient.Patient) -> None:
        """Calculate the BCN-BIO score."""

class SmartBridge(QObject):
    """The bridge for the SMART score."""
    def calculateScore(self, patient: cadicalc.patient.patient.Patient) -> None:
        """Calculate the SMART score."""

class Smart2Bridge(QObject):
    """The bridge for the SMART-2 score."""
    def calculateScore(self, patient: cadicalc.patient.patient.Patient) -> None:
        """Calculate the SMART-2 score."""
