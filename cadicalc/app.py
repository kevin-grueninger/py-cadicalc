"""Application module for the cadicalc application."""

import logging
import os
import sys
from typing import Any, Self

import ujson
from PySide6.QtCore import QUrl
from PySide6.QtQml import QQmlApplicationEngine, qmlRegisterSingletonType, qmlRegisterType
from PySide6.QtWidgets import QApplication

from . import file, resource
from .gui import (
    BcnBioBridge,
    Bridge,
    ChadsVascBridge,
    CreatePatientBridge,
    LogModel,
    MainBridge,
    PatientDataModel,
    Smart2Bridge,
    SmartBridge,
    TableModel,
    TopbarBridge,
    TranslationBridge,
    ValidatorBridge,
)
from .gui.score_manager import ScoreManagerBridge


class ListHandler(logging.Handler):
    """Custom logging handler that stores log records in a list."""

    def __init__(self, log_list: list[tuple[str, str]], log_model: LogModel):
        super().__init__()
        self.log_list = log_list
        self.log_model = log_model

    def emit(self, record: logging.LogRecord) -> None:
        """Store the log record in the list and notify the model."""
        log_entry = self.format(record)
        level = record.levelname
        self.log_list.append((level, log_entry))
        self.log_model.layoutChanged.emit()  # Notify the model that the data has changed


def setup_logging_handler() -> tuple[list[tuple[str, str]], LogModel, ListHandler]:
    """Set up logging handler and return components."""
    log_list: list[tuple[str, str]] = []
    log_model = LogModel(log_list)
    list_handler = ListHandler(log_list, log_model)
    logging.getLogger().addHandler(list_handler)
    return log_list, log_model, list_handler


class App:
    """App wraps the variables of the apps, the gui bridges and app engine."""

    _instance: Self | None = None

    def _register_qml_types(self, _type: type, name: str) -> None:
        """Register QML types."""
        qmlRegisterType(_type, "Cadicalc", 1, 0, name)  # type: ignore

    def _register_style_singleton(self) -> None:
        """Register the Style singleton type with QML."""
        # Register the Style singleton
        qmlRegisterSingletonType(
            QUrl.fromLocalFile("resources/gui/Style/Style.qml"),
            "Gui",  # type: ignore
            1,
            0,
            "Style",  # type: ignore
        )  # type: ignore

    def _load_resources(self) -> None:
        """Load resources for the application."""
        assert "patientDataModel" in self.bridges, "patientDataModel bridge must be present"

        rm = resource.ResourceManager.instance()
        rm.add_resource(
            "data/patientDataModel", resource.Resource(self.bridges["patientDataModel"])
        )  # patient_data_model

        # Register GUI resources
        rm.add_resource("gui/main", "resources/gui/Main.qml")
        
        # Load units data for drug dosages and parameter units
        try:
            with open("resources/data/units.json", encoding="utf-8") as units_file:
                units_data = ujson.load(units_file)
            rm.add_resource("data/units", resource.Resource(units_data))
            logging.debug("Units data loaded with %d drug units and %d parameter units", 
                         len(units_data.get("drug_units", {})), 
                         len(units_data.get("parameter_units", {})))
        except Exception as e:
            logging.error("Failed to load units data: %s", e)
            rm.add_resource("data/units", resource.Resource({"drug_units": {}, "parameter_units": {}}))
        
        # Load clinical data using deferred loading to avoid blocking startup
        try:
            # Try eager loading first for small files
            with open("resources/data/clinical_data.json", encoding="utf-8") as clinical_file:
                clinical_data = ujson.load(clinical_file)
            # If file is small enough, load it immediately
            if len(str(clinical_data)) < 100000:  # Less than ~100KB when serialized
                rm.add_resource("data/clinical_data", resource.Resource(clinical_data))
                logging.debug("Clinical data loaded eagerly with %d keys", len(clinical_data))
            else:
                # For larger files, use deferred loading
                rm.add_deferred(
                    "data/clinical_data",
                    resource.Then(lambda: "resources/data/clinical_data.json")
                    .then(resource.later_load_file)
                    .then(ujson.loads),
                )
                logging.debug("Clinical data loading deferred due to size")
        except Exception as e:
            logging.error("Failed to load clinical data: %s", e)
            # Fall back to deferred loading
            rm.add_deferred(
                "data/clinical_data",
                resource.Then(lambda: "resources/data/clinical_data.json")
                .then(resource.later_load_file)
                .then(ujson.loads),
            )

        # TODO remove this later
        # load the graph data
        for graph_file in os.walk("resources/data/graphs"):
            for graph in graph_file[2]:
                if graph.endswith(".json"):
                    name = graph.split(".")[0]
                    graph_path = graph  # Create a stable reference
                    rm.add_later(
                        f"data/graphs/{name}",
                        resource.Then(lambda g=graph_path: f"resources/data/graphs/{g}")
                        .then(resource.later_load_file)
                        .then(ujson.loads),
                    )

        file.load_rules()
        file.load_rule_text()

    def _add_bridges_to_resource_manager(self) -> None:
        """Add bridges to the resource manager."""
        with resource.ResourceManager.instance() as rm:
            for name, bridge in self.bridges.items():
                rm.add_resource(f"gui/{name}", resource.Resource(bridge))

    def _register_context_properties(self, properties: dict) -> None:
        """Register all bridge instances with QML engine."""
        for name, prop in properties.items():
            self.engine.rootContext().setContextProperty(name, prop)
            logging.debug(f"Registered context property: {name}")

    def register_qml_types(self, _type: type, name: str) -> None:
        """Register QML types."""
        qmlRegisterType(_type, "Cadicalc", 1, 0, name)  # type: ignore

    def _register_qml_modules(self) -> None:
        """Register QML modules."""
        self.engine.addImportPath("resources/gui/")

    def __init__(self, bridges: dict[str, Bridge]):
        assert self._instance is None, "Only one app instance allowed"
        # Set the application style to Basic for a light, neutral appearance
        from PySide6.QtQuickControls2 import QQuickStyle

        QQuickStyle.setStyle("Basic")

        # Check if QApplication already exists, create one if it doesn't
        existing_app = QApplication.instance()
        if existing_app is not None:
            self.app = existing_app
        else:
            self.app = QApplication(sys.argv)
        self.engine = QQmlApplicationEngine()
        self.bridges: dict[str, Any] = bridges
        self._add_bridges_to_resource_manager()
        _log_list, log_model, _ = setup_logging_handler()
        self.bridges |= {"logModel": log_model}
        self._register_context_properties(properties=self.bridges)
        self._register_qml_modules()

        # Register QML types
        qmlRegisterType(QUrl.fromLocalFile("resources/gui/TText.qml"), "Gui", 1, 0, "TText")  # type: ignore
        qmlRegisterType(ScoreManagerBridge, "Gui", 1, 0, "ScoreManagerBridge")  # type: ignore

        self._load_resources()
        self._register_style_singleton()
        App._instance = self

    @classmethod
    def instance(cls) -> Self | None:
        """Return the App instance object."""
        return cls._instance

    def bridge(self, name: str) -> Bridge | None:
        """Return bridge by name."""
        return self.bridges.get(name)

    def load(self, main: str) -> None:
        """Load the main QML file."""
        self.engine.load(main)

    def shutdown(self) -> None:
        """Properly shutdown the application and cleanup resources."""
        logging.info("Shutting down application...")

        # Shutdown deferred loading thread pool
        rm = resource.ResourceManager.instance()
        rm.shutdown_deferred_loading()

        # Clear resource manager instance
        resource.ResourceManager._instance = None
        App._instance = None

        logging.info("Application shutdown complete")


def create_gui_bridges() -> dict[str, Bridge]:
    """Create and return all GUI bridge instances."""
    bridges = {
        "mainBridge": MainBridge(),
        "topbarBridge": TopbarBridge(),
        "patientDataModel": PatientDataModel(),
        "chadsVascBridge": ChadsVascBridge(),
        "bcnBioBridge": BcnBioBridge(),
        "smartBridge": SmartBridge(),
        "smart2Bridge": Smart2Bridge(),
        "createPatientBridge": CreatePatientBridge(),
        "validatorBridge": ValidatorBridge(),
        "translate": TranslationBridge(),
        "tableModel": TableModel(),
        "scoreManagerBridge": ScoreManagerBridge(),
    }
    return bridges
