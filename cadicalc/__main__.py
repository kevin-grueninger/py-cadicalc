"""Main entry point for the cadicalc package.

This module is the main eor the cadicalc package. It is responsible
for parsing command line arguments, reading the configuration file, and running
the main application.
"""

import argparse
import logging
import sys
import tomllib
from datetime import date
from typing import Callable, Never, TypeVar

import ujson
from PySide6.QtGui import QGuiApplication
from PySide6.QtQml import QQmlApplicationEngine

from . import gui, resource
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


def run_cadicalc(config: Config) -> Never:
    """Run the cadicalc application."""
    app = QGuiApplication(sys.argv)
    engine = QQmlApplicationEngine()

    # Create a list to store log records
    log_list: list[tuple[str, str]] = []
    log_model = gui.LogModel(log_list)
    list_handler = ListHandler(log_list, log_model)
    formatter = logging.Formatter("[%(asctime)s][%(levelname)s] %(message)s")
    list_handler.setFormatter(formatter)
    logging.getLogger().addHandler(list_handler)

    logging.info("Starting cadicalc version %s", config.version)

    engine.rootContext().setContextProperty("logModel", log_model)

    main_bridge = gui.MainBridge()
    topbar_bridge = gui.TopbarBridge()
    tablerow_bridge = gui.TableRowBridge()
    patient_data_model = gui.PatientDataModel()
    chads_vasc_bridge = gui.ChadsVascBridge()
    bcn_bio_bridge = gui.BcnBioBridge()
    smart_bridge = gui.SmartBridge()
    smart2_bridge = gui.Smart2Bridge()
    create_patient_bridge = gui.CreatePatientBridge()
    validator_bridge = gui.ValidatorBridge()
    table_model = gui.TableModel()  # Add TableModel instance

    resource.ResourceManager.instance().add_resource(
        "data/patientDataModel", resource.Resource(patient_data_model)
    )

    engine.rootContext().setContextProperty("mainBridge", main_bridge)
    engine.rootContext().setContextProperty("topbarBridge", topbar_bridge)
    engine.rootContext().setContextProperty("tableRowBridge", tablerow_bridge)
    engine.rootContext().setContextProperty("patientDataModel", patient_data_model)
    engine.rootContext().setContextProperty("chadsVascBridge", chads_vasc_bridge)
    engine.rootContext().setContextProperty("bcnBioBridge", bcn_bio_bridge)
    engine.rootContext().setContextProperty("smartBridge", smart_bridge)
    engine.rootContext().setContextProperty("smart2Bridge", smart2_bridge)
    engine.rootContext().setContextProperty("createPatientBridge", create_patient_bridge)
    engine.rootContext().setContextProperty("validatorBridge", validator_bridge)
    engine.rootContext().setContextProperty("tableModel", table_model)  # Expose to QML

    engine.load(str(resource.ResourceManager.instance()["gui/main"]))

    if not engine.rootObjects():
        sys.exit(-1)
    sys.exit(app.exec())


def ensure_config(
    config: tomllib.TOMLDecodeError | OSError | Config,
) -> Config:
    """Check the config file and ensure a valid Config object is returned."""
    if isinstance(config, Config):
        return config
    if isinstance(config, tomllib.TOMLDecodeError):
        logging.error("Error reading config file: %s", config)
        exit(1)
    if isinstance(config, OSError):
        logging.error("No config file found, creating default config")
        return Config()
    logging.error("Invalid config file")
    exit(1)


if __name__ == "__main__":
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

    config: Config

    # create config
    conf_file: str = args.config or "config.toml"
    config = ensure_config(read_config(conf_file))

    # setup logging level
    logger.setLevel(config.log_level)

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
        # Register Validators
        manager.add_resource("data/validators", {})  # type: ignore

        def _register_validator(validator_key: str, validator: Callable[[T], bool]) -> None:
            manager = resource.ResourceManager.instance()
            validators: dict = manager["data/validators"]  # type: ignore
            validators[validator_key] = resource.CallableResource[T, bool](validator)

        _register_validator(
            "patient.medical_data.Dob",
            lambda dob: isinstance(dob, date) and (0 < dob.year - date.today().year < 150),
        )
        _register_validator("Height", lambda height: isinstance(height, int) and 0 < height < 300)

        _register_validator("Weight", lambda weight: isinstance(weight, int) and 0 < weight < 800)

    run_cadicalc(config)
