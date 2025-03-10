"""Main entry point for the cadicalc package.

This module is the main entry point for the cadicalc package. It is responsible
for parsing command line arguments, reading the configuration file, and running
the main application.
"""

import argparse
import logging
import sys
from typing import Any, Self, TypeVar

import tomlkit
import tomlkit.exceptions
import ujson
from PySide6.QtQml import QQmlApplicationEngine, qmlRegisterType
from PySide6.QtWidgets import QApplication

from . import file, graph, gui, resource
from .config import Config, read_config

T = TypeVar("T")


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


class App:
    """App wraps the variables of the apps, the gui bridges and app engine."""

    _instance: Self | None = None

    def _register_qml_types(self, _type: type, name: str) -> None:
        """Register QML types."""
        qmlRegisterType(_type, "Cadicalc", 1, 0, name)  # type: ignore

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

        # Register Validators
        # rm.add_resource(key="data/validators", resource={})  # type: ignore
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
        self.app: QApplication = QApplication(sys.argv)
        self.engine = QQmlApplicationEngine()
        self.bridges: dict[str, Any] = bridges
        self._add_bridges_to_resource_manager()
        _log_list, log_model, _ = setup_logging_handler()
        self.bridges |= {"logModel": log_model}
        self._register_context_properties(properties=self.bridges)
        self._load_resources()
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


def setup_logging_handler() -> tuple[list[tuple[str, str]], gui.LogModel, ListHandler]:
    """Set up logging handler and return components."""
    log_list: list[tuple[str, str]] = []
    log_model = gui.LogModel(log_list)
    list_handler = ListHandler(log_list, log_model)
    formatter = logging.Formatter("[%(asctime)s][%(levelname)s] %(message)s")
    list_handler.setFormatter(formatter)
    logging.getLogger().addHandler(list_handler)
    return log_list, log_model, list_handler


def run_cadicalc() -> None:
    """Run the cadicalc application."""
    app = App(bridges=create_gui_bridges())
    app.load(str(resource.ResourceManager.instance()["gui/main"]))
    # bridges["tableModel"].load(rm["data/clinical_data"])  # type: ignore

    app.register_qml_types(gui.ScoreBridge, "Score")
    app.register_qml_types(graph.BarGraphItem, "BarGraph")

    if not app.engine.rootObjects():
        sys.exit(-1)
    sys.exit(app.app.exec())


def ensure_config(
    loaded_config: tomlkit.exceptions.TOMLKitError | OSError | Config,
) -> Config:
    """Check the config file and ensure a valid Config object is returned."""
    if isinstance(loaded_config, Config):
        return loaded_config
    if isinstance(loaded_config, tomlkit.exceptions.TOMLKitError):
        logging.error("Error reading config file: %s", loaded_config)
        sys.exit(1)
    if isinstance(loaded_config, OSError):
        logging.error("No config file found, creating default config")
        config = Config()
        file.save_config(config, None)  # use default path
        return config
    logging.error("Invalid config file")
    sys.exit(1)


def main() -> None:
    """Main entry point for cadicalc."""
    # set up logging
    logging.basicConfig(level=logging.DEBUG)

    logger = logging.getLogger()
    logger.setLevel(logging.DEBUG)
    # set logger format
    formatter = logging.Formatter("[%(asctime)s][%(levelname)s] %(message)s")
    for handler in logger.handlers:
        handler.setFormatter(formatter)

    # parse arguments and figure out whether to read the config
    # from a default location or from a file specified by the user

    parser = argparse.ArgumentParser(description="Calculate CADIs")
    parser.add_argument("--config", type=str, help="Path to the configuration file")
    args = parser.parse_args()

    # create config
    conf_file: str = args.config or "config.toml"
    try:
        config = read_config(conf_file)
    except (tomlkit.exceptions.TOMLKitError, OSError) as error:
        config = ensure_config(error)

    # setup logging level
    logger.setLevel(config.log_level.value)  # type: ignore

    with resource.ResourceManager.instance() as manager:
        # Register GUI resources
        manager.add_resource("gui/main", "resources/gui/Main.qml")
        manager.add_resource("gui/topbar", "resources/gui/Topbar.qml")

        manager.add_later(
            "data/text/display",
            resource.Then(lambda: "resources/data/display.json")
            .then(resource.later_load_file)
            .then(ujson.loads),
        )
        manager.add_later(
            "data/clinical_data",
            resource.Then(lambda: "resources/data/clinical_data.json")
            .then(resource.later_load_file)
            .then(ujson.loads),
        )

        # Register Validators
        file.load_rules()
        file.load_rule_text()
    logging.info("Starting cadicalc")
    run_cadicalc()  # type: ignore


if __name__ == "__main__":
    main()
