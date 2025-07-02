import logging
from . import file as file, resource as resource
from .gui import BcnBioBridge as BcnBioBridge, Bridge as Bridge, ChadsVascBridge as ChadsVascBridge, CreatePatientBridge as CreatePatientBridge, LogModel as LogModel, MainBridge as MainBridge, PatientDataModel as PatientDataModel, Smart2Bridge as Smart2Bridge, SmartBridge as SmartBridge, TableModel as TableModel, TopbarBridge as TopbarBridge, TranslationBridge as TranslationBridge, ValidatorBridge as ValidatorBridge
from _typeshed import Incomplete
from typing import Self

class ListHandler(logging.Handler):
    """Custom logging handler that stores log records in a list."""
    log_list: Incomplete
    log_model: Incomplete
    def __init__(self, log_list: list[tuple[str, str]], log_model: LogModel) -> None: ...
    def emit(self, record: logging.LogRecord) -> None:
        """Store the log record in the list and notify the model."""

def setup_logging_handler() -> tuple[list[tuple[str, str]], LogModel, ListHandler]:
    """Set up logging handler and return components."""

class App:
    """App wraps the variables of the apps, the gui bridges and app engine."""
    def register_qml_types(self, _type: type, name: str) -> None:
        """Register QML types."""
    app: Incomplete
    engine: Incomplete
    bridges: Incomplete
    def __init__(self, bridges: dict[str, Bridge]) -> None: ...
    @classmethod
    def instance(cls) -> Self | None:
        """Return the App instance object."""
    def bridge(self, name: str) -> Bridge | None:
        """Return bridge by name."""
    def load(self, main: str) -> None:
        """Load the main QML file."""
    def shutdown(self) -> None:
        """Properly shutdown the application and cleanup resources."""

def create_gui_bridges() -> dict[str, Bridge]:
    """Create and return all GUI bridge instances."""
