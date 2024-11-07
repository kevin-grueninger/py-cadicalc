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

    @Slot(QUrl)
    def save_file(self, url: QUrl) -> bool:  # TODO return error type instead of bool
        """Save the file or open the save dialog."""
        filename = url.toLocalFile()
        logging.debug("Saving to file `%s`", filename)
        if not filename:
            logging.debug("No file selected.")
            return False

        patient = resource.ResourceManager.instance()["data/patient"]

        if patient is None:
            logging.warning("No patient data to save.")
            return False

        file_format = (Path(filename).suffix)[1:]
        if isinstance(patient, cadicalc.patient.patient.Patient):
            file.save_patient_data(patient, Path(filename), file_format)

        return True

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
    def new_patient(
        self,
    ) -> None:
        """Create a new patient."""
        logging.debug("New patient")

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


class CreatePatientBridge(QObject):
    """The bridge for creating a new patient."""

    @Slot()
    def create_patient(self) -> None:
        """Create a new patient."""
        logging.debug("Creating new patient")

    @Slot(result="QStringList")  # type: ignore
    def get_patient_fields(self) -> list:
        """Get the field names of the patient attributes."""
        patient_info = resource.ResourceManager.instance()["data/text/display"][  # type: ignore
            "patient_info"
        ]
        return [
            patient_info[field]
            for field in cadicalc.patient.patient.Patient.__dataclass_fields__.keys()
            if field != "parameters"  # TODO add get parameter names function in patient
        ]

    @Slot(result="QStringList")  # type: ignore
    def get_medical_fields(self) -> list:
        """Get the field names of the parameter attributes."""
        medical_data_display = resource.ResourceManager.instance()["data/text/display"][  # type: ignore
            "medical_data"
        ]
        parameter_fields = [
            medical_data_display[field]  # type: ignore
            for field in cadicalc.patient.patient.Parameters.__dataclass_fields__.keys()
        ]

        return parameter_fields


class ValidatorBridge(QObject):
    """The bridge for validating text input based on data type."""

    @Slot(str, str, result=bool)
    def validate(self, input_text: str, data_type: str) -> bool:
        """Validate the input text based on the data type."""
        # Iterate over Parameters dataclass's members and call validate function

        if len(input_text) < 3:
            logging.debug("Validation failed: Text is too short.")
            return False

        from cadicalc.resource import ResourceManager as rm

        validator = rm.instance()["data/validators"].get(data_type)  # type: ignore
        if validator is None:
            # No validator found, skip validation
            return True
        return validator(input_text)
