"""The GUI components of the program."""

import logging
import sys
from enum import Enum
from pathlib import Path

from PySide6.QtCore import Property, QObject, Slot

import cadicalc.logic as logic
import cadicalc.patient as patient
import cadicalc.resource as resource

# package root dir of cadicalc
_GUI_RESOURCE_ROOT = Path(sys.modules["cadicalc"].__file__).parent / ".." / "resources" / "gui"


# resource manager keys
class ComponentKey(Enum):
    """The keys for the resource manager."""

    MAIN = (_GUI_RESOURCE_ROOT / "Main.qml").as_posix()
    TOPBAR = (_GUI_RESOURCE_ROOT / "Topbar.qml").as_posix()
    FILE = (_GUI_RESOURCE_ROOT / "File.qml").as_posix()
    TABLE = (_GUI_RESOURCE_ROOT / "Table.qml").as_posix()


class MainBridge(QObject):
    """The main window of the program."""

    @Slot()
    def open_file_dialog(self) -> None:
        """Open the file dialog."""
        logging.debug("Open file dialog")

    @Slot()
    def save_file(self) -> None:
        """Save the file or open the save dialog."""
        logging.debug("Save file")

    @Slot()
    def load_file(self) -> None:
        """Open the file dialog to load a file."""
        logging.debug("Load file")

    @Slot()
    def create_file(self) -> None:
        """Open a dialog to create a new file."""
        logging.debug("Create file")

    @Slot()
    def close_file(self) -> None:
        """Close the active file and clear the data, returning to a blank project."""
        logging.debug("Close file")

    @Slot()
    def print_file(self) -> None:
        """Print the file using the system's print dialog."""
        logging.debug("Print file")

    @Slot()
    def exit(self) -> None:
        """Clean up and exit the program."""
        logging.debug("Exit")


class TopbarBridge(QObject):
    """The programs header containing the menu bar and status displays."""

    @Slot()
    def open_profile(self) -> None:
        """Open the profile of the patient."""
        logging.debug("Open profile")
        resource.ResourceManager.instance().get_resource("data/patientDataModel").add_row(
            "Name", "Value"
        )


class TableRowBridge(QObject):
    """The bridge for the table row containing the patient's test data."""

    @Property(str)
    def name(self) -> str:
        """The name of the test."""  # TODO remove dummy data
        return "Name"

    @Property(str)
    def value(self) -> str:
        """The value of the test."""  # TODO remove dummy data
        return "Value"


class PatientInfo(QObject):
    """The patient information model."""

    @Property(str)
    def name(self) -> str:
        """The name of the patient."""
        return "John Doe"


class ChadsVascBridge(QObject):
    """The bridge for the CHA₂DS₂-VASc score."""

    @Slot()
    def calculateScore(self) -> None:
        """Calculate the CHA₂DS₂-VASc score."""
        logging.debug("Calculating CHA₂DS₂-VASc Score")
        _patient = patient.Patient()  # Replace with actual patient data
        score = logic.chads_vasc(_patient)
        logging.debug(f"CHA₂DS₂-VASc Score: {score}")


class BcnBioBridge(QObject):
    """The bridge for the BCN-BIO score."""

    @Slot()
    def calculateScore(self) -> None:
        """Calculate the BCN-BIO score."""
        logging.debug("Calculating BCN-BIO Score")
        _patient = patient.Patient()  # Replace with actual patient data
        score = logic.bcn_bio(_patient)
        logging.debug(f"BCN-BIO Score: {score}")


class SmartBridge(QObject):
    """The bridge for the SMART score."""

    @Slot()
    def calculateScore(self) -> None:
        """Calculate the SMART score."""
        logging.debug("Calculating SMART Score")
        _patient = patient.Patient()  # Replace with actual patient data
        score = logic.smart(_patient)
        logging.debug(f"SMART Score: {score}")


class Smart2Bridge(QObject):
    """The bridge for the SMART-2 score."""

    @Slot()
    def calculateScore(self) -> None:
        """Calculate the SMART-2 score."""
        logging.debug("Calculating SMART-2 Score")
        _patient = patient.Patient()  # Replace with actual patient data
        score = logic.smart2(_patient)
        logging.debug(f"SMART-2 Score: {score}")
