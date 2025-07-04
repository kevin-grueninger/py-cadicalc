"""Main and Topbar bridges.

This module contains the MainBridge and TopbarBridge classes that handle the
main window and top bar functionality.
"""

import logging
from pathlib import Path

from PySide6.QtCore import QObject, QUrl, Slot

from .. import file, resource, translate, util
from ..config import Config
from ..patient import Patient
from ..patient.parameters import Parameters
from ..translate import translate_text
from .core import Bridge


class MainBridge(Bridge, QObject):
    """The main window of the program."""

    @Slot(QUrl)  # type: ignore
    def save_file(self, url: QUrl) -> bool:
        """Save the current patient data to a file."""
        filename = url.toLocalFile()
        logging.debug("Saving to file `%s`", filename)
        if not filename:
            logging.debug("No file selected.")
            return False

        _patient = resource.ResourceManager.instance()["data/patient"]

        if _patient is None:
            logging.warning("No patient data to save.")
            return False

        if isinstance(_patient, Patient):
            # Use the global SaveFileManager for better change tracking
            save_manager = file.get_save_file_manager()

            # Set config data if available
            config_resource = resource.ResourceManager.instance()["data/config"]
            assert isinstance(config_resource, Config), "Config resource must be of type Config."
            if config_resource is not None:
                save_manager.set_config_data(config_resource)

            # Save using the new system (defaults to SaveFile format)
            result = save_manager.save_to_file(_patient, Path(filename))

            if result is not None:
                logging.error("Failed to save patient data: %s", result)
                return False

        return True

    @Slot()
    def open_file_dialog(self) -> None:
        """Open the file dialog."""
        logging.debug("Open file dialog")

    @Slot(QUrl)  # type: ignore
    def load_file(self, url: QUrl) -> None:
        """Open the file dialog to load a file."""
        filename: str = url.toLocalFile()
        logging.debug("Load file `%s`", filename)
        if not filename:
            logging.debug("No file selected.")
            return

        # Use the global SaveFileManager for better state tracking
        save_manager = file.get_save_file_manager()
        patient = save_manager.load_from_file(Path(filename))

        if patient is None:
            logging.warning("Failed to load patient data.")
            return
        if isinstance(patient, OSError):
            logging.error("Failed to load patient data: %s", patient)
            return

        resource.ResourceManager.instance().add_resource("data/patient", resource.Resource(patient))
        patient_data_model: object | None = resource.ResourceManager.instance()[
            "data/patientDataModel"
        ]
        if patient_data_model is not None:
            # Import here to avoid circular imports
            from .models import PatientDataModel

            if isinstance(patient_data_model, PatientDataModel):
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

        patient_data_model: object | None = resource.ResourceManager.instance()[
            "data/patientDataModel"
        ]
        if patient_data_model is not None:
            # Import here to avoid circular imports
            from .models import PatientDataModel

            if isinstance(patient_data_model, PatientDataModel):
                patient_data_model.reset()

    @Slot()
    def print_file(self) -> None:
        """Print the file using the system's print dialog."""
        logging.debug("Print file")

    @Slot(str, QUrl)  # type: ignore
    def export_file(self, format: str, destination: QUrl) -> None:
        """Export the file using the system's export dialog."""
        from ..file import save_csv

        logging.debug("Export file")

        filename: str = destination.toLocalFile()
        match format.lower():
            case "pdf":
                logging.debug("Exporting to PDF")
            case "csv":
                logging.debug("Exporting to CSV")

                patient = resource.ResourceManager.instance()["data/patient"]
                if patient is None:
                    logging.warning("No patient data to export.")
                    return
                assert isinstance(patient, Patient), "Patient data is not a Patient instance."
                patient_dict = util.object_to_dict(patient)
                if patient_dict is None or not isinstance(patient_dict, dict):
                    logging.warning("Failed to convert patient data to dict.")
                    return
                flattened = util.flatten_preserve_keys(patient_dict)
                save_csv(flattened, filename)
            case "xlsx":
                logging.debug("Exporting to XLSX")
            case _:
                logging.warning("Unknown export format: %s", format)

    @Slot()
    def exit(self) -> None:
        """Clean up and exit the program."""
        logging.debug("Exit")

    @Slot(result="QVariantList")  # type: ignore
    def get_rules_text(self) -> list[str]:
        """Return the rules as text list."""
        with resource.ResourceManager.instance() as rm:
            rules = rm["data/rules"]
            if rules is None:
                return []
            assert isinstance(rules, list), "Rules must be a list."
            return [
                {
                    "identifier": translate.translate_text(f"k_{rule.ident}"),
                    "expression": rule.expr.human_readable(
                        translator=lambda s: translate.translate_text(f"k_{s!s}")
                    ),
                }
                for rule in rules
            ]  # type: ignore

    @Slot(result="QVariantList")  # type: ignore
    def get_bcn_bio_keys(self) -> list[str]:
        return util.get_bcn_bio_keys()

    @Slot(result="QVariantList")  # type: ignore
    def get_hazard_ratio_keys(self) -> list[str]:
        return util.get_hazard_ratio_keys()

    @Slot(result="QVariantList")  # type: ignore
    def get_clinical_data_keys(self) -> list[str]:
        return util.get_clinical_data_keys()

    @Slot(result="QVariantList")  # type: ignore
    def get_chads_vasc_keys(self) -> list[str]:
        return util.get_chads_vasc_keys()

    @Slot(result="QVariantList")  # type: ignore
    def get_smart_keys(self) -> list[str]:
        return util.get_smart_keys()

    @Slot(result="QVariantList")  # type: ignore
    def get_patient_keys(self) -> list[str]:
        keys = util.get_clinical_data_keys()

        # remove the keys that do not have a min/max field in medical data
        with resource.ResourceManager.instance() as rm:
            clinical_data: dict = rm["data/clinical_data"]  # type: ignore
            if clinical_data is None:
                raise ValueError("No clinical data loaded.")
        filtered_clinical_keys = []
        for key in keys:
            if not isinstance(clinical_data[key], dict):
                continue
            if (
                clinical_data.get(key) is None
                or "min" not in clinical_data[key]
                or "max" not in clinical_data[key]
            ):
                continue
            filtered_clinical_keys.append(key)

        return filtered_clinical_keys

    @Slot(str, result="QStringList")  # type: ignore
    def search(self, text: str) -> list[str]:
        """Search for clinical keys matching the given text."""
        keys = [translate_text(f"k_{key}") for key in Parameters.__dataclass_fields__.keys()]  # pylint: disable=no-member # false positive
        matches = util.fuzzy_match(
            text,
            keys,
            threshold=0.5,
            best_n=10,
        )
        if not matches:
            return []
        return matches if isinstance(matches, list) else [matches]


class TopbarBridge(Bridge, QObject):
    """The programs header containing the menu bar and status displays."""

    @Slot()
    def open_profile(self) -> None:
        """Open the profile of the patient."""
        logging.debug("Open profile")
