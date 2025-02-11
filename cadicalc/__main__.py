"""Main entry point for the cadicalc package.

This module is the main entry point for the cadicalc package. It is responsible
for parsing command line arguments, reading the configuration file, and running
the main application.
"""

import argparse
import logging
import sys
from datetime import date
from typing import Callable, TypeVar

import tomlkit
import tomlkit.exceptions
import ujson
from PySide2.QtCore import QUrl
from PySide2.QtQml import QQmlApplicationEngine, qmlRegisterType
from PySide2.QtWidgets import QApplication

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


def create_gui_bridges() -> tuple:
    """Create and return all GUI bridge instances."""
    return (
        gui.MainBridge(),
        gui.TopbarBridge(),
        gui.PatientDataModel(),
        gui.ChadsVascBridge(),
        gui.BcnBioBridge(),
        gui.SmartBridge(),
        gui.Smart2Bridge(),
        gui.CreatePatientBridge(),
        gui.ValidatorBridge(),
        gui.TranslationBridge(),
        gui.TableModel(),
    )


def setup_logging_handler() -> tuple[list[tuple[str, str]], gui.LogModel, ListHandler]:
    """Set up logging handler and return components."""
    log_list: list[tuple[str, str]] = []
    log_model = gui.LogModel(log_list)
    list_handler = ListHandler(log_list, log_model)
    formatter = logging.Formatter("[%(asctime)s][%(levelname)s] %(message)s")
    list_handler.setFormatter(formatter)
    logging.getLogger().addHandler(list_handler)
    return log_list, log_model, list_handler


def register_qml_context_properties(
    engine: QQmlApplicationEngine, bridges: tuple, log_model: gui.LogModel
) -> None:
    """Register all bridge instances with QML engine."""
    (
        main_bridge,
        topbar_bridge,
        patient_data_model,
        chads_vasc_bridge,
        bcn_bio_bridge,
        smart_bridge,
        smart2_bridge,
        create_patient_bridge,
        validator_bridge,
        translation_bridge,
        table_model,
    ) = bridges

    context_properties = {
        "logModel": log_model,
        "mainBridge": main_bridge,
        "topbarBridge": topbar_bridge,
        "patientDataModel": patient_data_model,
        "chadsVascBridge": chads_vasc_bridge,
        "bcnBioBridge": bcn_bio_bridge,
        "smartBridge": smart_bridge,
        "smart2Bridge": smart2_bridge,
        "createPatientBridge": create_patient_bridge,
        "validatorBridge": validator_bridge,
        "translate": translation_bridge,
        "tableModel": table_model,
    }

    for name, bridge in context_properties.items():
        engine.rootContext().setContextProperty(name, bridge)


def run_cadicalc(config: Config) -> None:
    """Run the cadicalc application."""
    app = QApplication(sys.argv)

    app.setOrganizationName("no organization name")
    app.setOrganizationDomain("no organization domain")
    app.setApplicationName("Cadicalc")


    engine = QQmlApplicationEngine()

    _, log_model, _ = setup_logging_handler()
    logging.info("Starting cadicalc version %s", config.version)

    bridges = create_gui_bridges()
    register_qml_context_properties(engine, bridges, log_model)

    # register types
    qmlRegisterType(gui.ScoreBridge, "Cadicalc", 1, 0, "Score")  # type: ignore
    qmlRegisterType(graph.BarGraphItem, "Cadicalc", 1, 0, "BarGraph")  # type: ignore

    rm = resource.ResourceManager.instance()
    rm.add_resource("data/patientDataModel", resource.Resource(bridges[2]))  # patient_data_model

    bridges[2].load_patient(file.import_patient_data("parameters.toml"))  # type: ignore
    engine.load(str(rm["gui/main"]))

    bridges[-1].load(rm["data/clinical_data"])  # type: ignore

    if not engine.rootObjects():
        sys.exit(-1)
    sys.exit(app.exec_())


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
        manager.add_resource(key="data/validators", resource={})  # type: ignore

        def _register_validator(validator_key: str, validator: Callable[[T], bool]) -> None:
            _manager = resource.ResourceManager.instance()
            validators: dict = _manager["data/validators"]  # type: ignore
            validators[validator_key] = resource.CallableResource[T, bool](validator)

        _register_validator(
            "patient.medical_data.Dob",
            lambda dob: isinstance(dob, date) and (0 < dob.year - date.today().year < 150),
        )
        _register_validator("Height", lambda height: isinstance(height, int) and 0 < height < 300)

        _register_validator("Weight", lambda weight: isinstance(weight, int) and 0 < weight < 800)

    run_cadicalc(config)  # type: ignore


if __name__ == "__main__":
    main()
