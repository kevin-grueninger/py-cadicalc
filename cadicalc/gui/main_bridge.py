"""Main and Topbar bridges.

This module contains the MainBridge and TopbarBridge classes that handle the
main window and top bar functionality.
"""

import json
import logging
from pathlib import Path

from PySide6.QtCore import Property, QObject, QUrl, Signal, Slot

from .. import file, report, resource, translate, util
from ..config import Config
from ..patient import Patient
from ..patient.parameters import Parameters
from ..translate import translate_text
from .core import Bridge
from .parameter_utils import get_parameter_info


class MainBridge(Bridge, QObject):
    """The main window of the program."""

    def _update_topbar_file_display(self) -> None:
        """Update the topbar file path display."""
        # Note: topbar is not currently used in Main.qml
        # This method is kept for potential future use
        pass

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

            # Update topbar file path display
            self._update_topbar_file_display()

            # Set autosave path after successful save
            try:
                patient_model = resource.ResourceManager.instance()["gui/patientDataModel"]
                if patient_model and hasattr(patient_model, "set_autosave_path"):
                    patient_model.set_autosave_path(filename)
            except (KeyError, AttributeError):
                pass  # No patient model available

        return True

    @Slot(QUrl)  # type: ignore
    def save_as_file(self, url: QUrl) -> bool:
        """Save the current patient data to a new file and switch to it."""
        filename = url.toLocalFile()
        logging.debug("Save As to file `%s`", filename)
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

            # Save to new file using the new system
            result = save_manager.save_to_file(_patient, Path(filename))

            if result is not None:
                logging.error("Failed to save patient data to new file: %s", result)
                return False

            # The save operation automatically updates the last_save_path,
            # which makes this the new active file

            # Update topbar file path display
            self._update_topbar_file_display()

            # Set autosave path to the new file after successful save
            try:
                patient_model = resource.ResourceManager.instance()["gui/patientDataModel"]
                if patient_model and hasattr(patient_model, "set_autosave_path"):
                    patient_model.set_autosave_path(filename)
            except (KeyError, AttributeError):
                pass  # No patient model available

            logging.info("Successfully saved as new file and switched context: %s", filename)

        return True

    @Slot(str, QUrl, result=bool)  # type: ignore
    def export_report_to_html(self, report_json: str, destination: QUrl) -> bool:
        """Export a report to an HTML file."""
        filename = destination.toLocalFile()
        if not filename:
            logging.warning("No destination selected for report export.")
            return False

        try:
            report_data: dict = json.loads(report_json) if report_json else {}
        except json.JSONDecodeError as exc:
            logging.error("Failed to parse report JSON: %s", exc)
            return False

        if not isinstance(report_data, dict):
            logging.error("Report payload is not a JSON object.")
            return False

        destination_path = Path(filename)

        try:
            export_result = report.export_report_to_html(report_data, destination_path)
        except Exception as exc:  # pragma: no cover - defensive logging
            logging.error("Report export failed: %s", exc, exc_info=True)
            return False

        if export_result.warnings:
            for warning in export_result.warnings:
                logging.warning("Report export warning: %s", warning)

        logging.info("Report exported to HTML: %s", destination_path)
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

        # Update topbar file path display after successful load
        self._update_topbar_file_display()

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

        # Clear the SaveFileManager state
        save_manager = file.get_save_file_manager()
        save_manager.clear_state()

        patient_data_model: object | None = resource.ResourceManager.instance()[
            "data/patientDataModel"
        ]
        if patient_data_model is not None:
            # Import here to avoid circular imports
            from .models import PatientDataModel

            if isinstance(patient_data_model, PatientDataModel):
                patient_data_model.reset()

        # Update topbar file path display after closing file
        self._update_topbar_file_display()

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
            rules = rm.get_resource("data/rules")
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

    @Slot(list, result="QVariantList")  # type: ignore
    def get_parameter_info(self, keys: list[str]) -> list[dict]:
        """Get parameter information for graph display in reports.

        Retrieves parameter data including actual patient values (if available),
        clinical data bounds, and normalized values for graph display.

        Args:
            keys: List of parameter keys to retrieve info for.

        Returns:
            List of dictionaries containing parameter information suitable
            for Report.qml graph components.
        """
        try:
            result = get_parameter_info(keys)
            logging.debug("get_parameter_info returning %d items for %d keys", len(result), len(keys))
            return result
        except Exception as e:
            logging.error("get_parameter_info error: %s", e, exc_info=True)
            return []


class TopbarBridge(Bridge, QObject):
    """The programs header containing the menu bar and status displays."""

    # Signal for active file path changes
    activeFilePathChanged = Signal()

    def __init__(self) -> None:
        super().__init__()
        self._active_file_path: str = ""

    @Property(str, notify=activeFilePathChanged)  # type: ignore
    def active_file_path(self) -> str:
        """Get the current active file path for display."""
        return self._active_file_path

    @Property(str, notify=activeFilePathChanged)  # type: ignore
    def active_file_name(self) -> str:
        """Get just the filename of the active file."""
        if self._active_file_path:
            return Path(self._active_file_path).name
        return ""

    @Slot()
    def update_file_path_display(self) -> None:
        """Update the file path display from SaveFileManager."""
        save_manager = file.get_save_file_manager()
        new_path = str(save_manager.last_save_path) if save_manager.last_save_path else ""

        if new_path != self._active_file_path:
            self._active_file_path = new_path
            self.activeFilePathChanged.emit()
            logging.debug("File path display updated: %s", new_path)

    @Slot()
    def clear_file_path_display(self) -> None:
        """Clear the file path display."""
        if self._active_file_path:
            self._active_file_path = ""
            self.activeFilePathChanged.emit()
            logging.debug("File path display cleared")

    @Slot()
    def open_profile(self) -> None:
        """Open the profile of the patient."""
        logging.debug("Open profile")
