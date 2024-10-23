"""The GUI components of the program."""

import logging
import sys
from enum import Enum
from pathlib import Path

from PySide6.QtCore import Property, QObject, QUrl, Slot

import cadicalc
import cadicalc.gui
import cadicalc.gui.table
import cadicalc.logic as logic
import cadicalc.patient
import cadicalc.resource as resource
from cadicalc import file

# package root dir of cadicalc
# we ignore the type here because we know that the module is always imported from the package
_GUI_RESOURCE_ROOT = Path(sys.modules["cadicalc"].__file__).parent / ".." / "resources" / "gui"  # type: ignore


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

    @Slot(QUrl)
    def load_file(self, url: QUrl) -> None:
        """Open the file dialog to load a file."""
        filename: str = url.toLocalFile()
        logging.debug("Load file `%s`", filename)
        if not filename:
            logging.debug("No file selected.")
            return
        patient = file.import_patient_data(Path(filename))
        if patient is None:
            logging.warning("Failed to load patient data.")
            return
        if isinstance(patient, OSError):
            logging.error("Failed to load patient data: %s", patient)
            return
        resource.ResourceManager.instance().add_resource(
            "data/patient", resource.Resource(patient)
        )
        patient_data_model: object | None = resource.ResourceManager.instance()[
            "data/patientDataModel"
        ]
        if patient_data_model is not None and isinstance(
            patient_data_model, cadicalc.gui.table.PatientDataModel
        ):
            patient_data_model.load_patient(patient)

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

        patient_data_model = resource.ResourceManager.instance()[
            "data/patientDataModel"
        ]

        if patient_data_model is None:
            logging.warning("No patient data model found.")
            return

        if not isinstance(
            patient_data_model,
            cadicalc.gui.table.PatientDataModel,
        ):
            logging.warning("Model is not of type PatientDataModel.")
            return

        patient = resource.ResourceManager.instance().get_resource("data/patient")

        if patient is None or not isinstance(patient, cadicalc.patient.patient.Patient):
            logging.warning("No patient data found.")
            return
        patient_data_model.load_patient(patient=patient)


class TableRowBridge(QObject):
    """The bridge for the table row containing the patient's test data."""

    @Property(str)  # type: ignore
    def name(self) -> str:
        """The name of the test."""  # TODO remove dummy data
        return "Name"

    @Property(str)  # type: ignore
    def value(self) -> str:
        """The value of the test."""  # TODO remove dummy data
        return "Value"


class ChadsVascBridge(QObject):
    """The bridge for the CHA₂DS₂-VASc score."""

    @Slot()
    def calculateScore(self, patient: cadicalc.patient.patient.Patient) -> None:
        """Calculate the CHA₂DS₂-VASc score."""
        logging.debug("Calculating CHA₂DS₂-VASc Score")
        score = logic.chads_vasc(patient)
        logging.debug(f"CHA₂DS₂-VASc Score: {score}")


class BcnBioBridge(QObject):
    """The bridge for the BCN-BIO score."""

    @Slot()
    def calculateScore(self, patient: cadicalc.patient.patient.Patient) -> None:
        """Calculate the BCN-BIO score."""
        logging.debug("Calculating BCN-BIO Score")
        _patient = None  # Replace with actual patient data
        score = logic.bcn_bio(patient)
        logging.debug(f"BCN-BIO Score: {score}")


class SmartBridge(QObject):
    """The bridge for the SMART score."""

    @Slot()
    def calculateScore(self, patient: cadicalc.patient.patient.Patient) -> None:
        """Calculate the SMART score."""
        logging.debug("Calculating SMART Score")
        _patient = None  # Replace with actual patient data
        score = logic.smart(patient)
        logging.debug(f"SMART Score: {score}")


class Smart2Bridge(QObject):
    """The bridge for the SMART-2 score."""

    @Slot()
    def calculateScore(self, patient: cadicalc.patient.patient.Patient) -> None:
        """Calculate the SMART-2 score."""
        logging.debug("Calculating SMART-2 Score")
        _patient = None  # Replace with actual patient data
        score = logic.smart2(patient)
        logging.debug(f"SMART-2 Score: {score}")
