from PySide6.QtCore import QObject, QUrl

from .. import file as file
from .. import resource as resource
from .. import translate as translate
from .. import util as util
from ..config import Config as Config
from ..patient import Patient as Patient
from ..patient.parameters import Parameters as Parameters
from ..translate import translate_text as translate_text
from .core import Bridge as Bridge

class MainBridge(Bridge, QObject):
    """The main window of the program."""
    def save_file(self, url: QUrl) -> bool:
        """Save the current patient data to a file."""
    def open_file_dialog(self) -> None:
        """Open the file dialog."""
    def load_file(self, url: QUrl) -> None:
        """Open the file dialog to load a file."""
    def new_patient(self) -> None:
        """Create a new patient."""
    def close_file(self) -> None:
        """Close the active file and clear the data, returning to a blank project."""
    def print_file(self) -> None:
        """Print the file using the system's print dialog."""
    def export_file(self, format: str, destination: QUrl) -> None:
        """Export the file using the system's export dialog."""
    def exit(self) -> None:
        """Clean up and exit the program."""
    def get_rules_text(self) -> list[str]:
        """Return the rules as text list."""
    def get_bcn_bio_keys(self) -> list[str]: ...
    def get_hazard_ratio_keys(self) -> list[str]: ...
    def get_clinical_data_keys(self) -> list[str]: ...
    def get_chads_vasc_keys(self) -> list[str]: ...
    def get_smart_keys(self) -> list[str]: ...
    def get_patient_keys(self) -> list[str]: ...
    def search(self, text: str) -> list[str]:
        """Search for clinical keys matching the given text."""

class TopbarBridge(Bridge, QObject):
    """The programs header containing the menu bar and status displays."""
    def open_profile(self) -> None:
        """Open the profile of the patient."""
