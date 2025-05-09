import logging
import os
import sys
from typing import Any, Self

import ujson
from PySide6.QtQml import QQmlApplicationEngine, qmlRegisterType, qmlRegisterSingletonType
from PySide6.QtWidgets import QApplication

from . import file, gui, resource, style


class ListHandler(logging.Handler):
    """Custom logging handler that stores log records in a list."""

    def __init__(self, log_list: list[tuple[str, str]], log_model: "gui.LogModel"):
        super().__init__()
        self.log_list = log_list
        self.log_model = log_model

    def emit(self, record: logging.LogRecord) -> None:
        """Store the log record in the list and notify the model."""
        log_entry = self.format(record)
        level = record.levelname
        self.log_list.append((level, log_entry))
        self.log_model.layoutChanged.emit()  # Notify the model that the data has changed


def setup_logging_handler() -> tuple[list[tuple[str, str]], gui.LogModel, ListHandler]:
    """Set up logging handler and return components."""
    log_list: list[tuple[str, str]] = []
    log_model = gui.LogModel(log_list)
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
        from PySide6.QtQml import qmlRegisterSingletonType
        from PySide6.QtCore import QUrl
        
        # Register the Style singleton
        qmlRegisterSingletonType(
            QUrl.fromLocalFile("resources/gui/Style.qml"),
            "Gui", 1, 0, "Style"
        )

    def _load_resources(self) -> None:
        """Load resources for the application."""
        assert "patientDataModel" in self.bridges, "patientDataModel bridge must be present"

        rm = resource.ResourceManager.instance()
        rm.add_resource(
            "data/patientDataModel", resource.Resource(self.bridges["patientDataModel"])
        )  # patient_data_model

        # Register GUI resources
        rm.add_resource("gui/main", "resources/gui/Main.qml")
        rm.add_resource("gui/topbar", "resources/gui/Topbar.qml")

        # Register data resources
        rm.add_later(
            "data/text/display",
            resource.Then(lambda: "resources/data/display.json")
            .then(resource.later_load_file)
            .then(ujson.loads),
        )
        rm.add_later(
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
                    rm.add_later(
                        f"data/graphs/{name}",
                        resource.Then(lambda: f"resources/data/graphs/{graph}")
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

    def register_qml_types(self, _type: type, name: str) -> None:
        """Register QML types."""
        qmlRegisterType(_type, "Cadicalc", 1, 0, name)  # type: ignore

    def __init__(self, bridges: dict[str, gui.Bridge]):
        assert self._instance is None, "Only one app instance allowed"
        # Set the application style to Basic for a light, neutral appearance
        from PySide6.QtQuickControls2 import QQuickStyle

        QQuickStyle.setStyle("Basic")

        self.app: QApplication = QApplication(sys.argv)
        self.engine = QQmlApplicationEngine()
        self.bridges: dict[str, Any] = bridges
        self._add_bridges_to_resource_manager()
        _log_list, log_model, _ = setup_logging_handler()
        self.bridges |= {"logModel": log_model}
        self._register_context_properties(properties=self.bridges)
        self._load_resources()
        self._register_style_singleton()
        App._instance = self

    @classmethod
    def instance(cls) -> Self | None:
        """Return the App instance object."""
        return cls._instance

    def bridge(self, name: str) -> gui.Bridge | None:
        """Return bridge by name."""
        return self.bridges.get(name)

    def load(self, main: str):
        """Load the main QML file."""
        self.engine.load(main)


def create_gui_bridges() -> dict[str, gui.Bridge]:
    """Create and return all GUI bridge instances."""
    bridges = {
        "mainBridge": gui.MainBridge(),
        "topbarBridge": gui.TopbarBridge(),
        "patientDataModel": gui.PatientDataModel(),
        "chadsVascBridge": gui.ChadsVascBridge(),
        "bcnBioBridge": gui.BcnBioBridge(),
        "smartBridge": gui.SmartBridge(),
        "smart2Bridge": gui.Smart2Bridge(),
        "createPatientBridge": gui.CreatePatientBridge(),
        "validatorBridge": gui.ValidatorBridge(),
        "translate": gui.TranslationBridge(),
        "tableModel": gui.TableModel(),
    }
    return bridges
