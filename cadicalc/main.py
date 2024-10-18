"""Main entry point for the application."""

import logging
import sys
from typing import Never

import tomlkit as toml
from PySide6.QtGui import QGuiApplication
from PySide6.QtQml import QQmlApplicationEngine

import cadicalc.config
import cadicalc.gui.gui as gui
import cadicalc.gui.log as log
import cadicalc.gui.table as table
import cadicalc.patient
import cadicalc.resource as resource


class ListHandler(logging.Handler):
    """Custom logging handler that stores log records in a list."""

    def __init__(self, log_list: list[str], log_model: log.LogModel):
        super().__init__()
        self.log_list = log_list
        self.log_model = log_model

    def emit(self, record: logging.LogRecord) -> None:
        """Store the log record in the list and notify the model."""
        log_entry = self.format(record)
        self.log_list.append(log_entry)
        self.log_model.layoutChanged.emit()  # Notify the model that the data has changed


def run_cadicalc(config: cadicalc.config.Config) -> Never:
    """Run the cadicalc application."""
    app = QGuiApplication(sys.argv)
    engine = QQmlApplicationEngine()

    # Create a list to store log records
    log_list: list[str] = []
    log_model = log.LogModel(log_list)
    list_handler = ListHandler(log_list, log_model)
    formatter = logging.Formatter("[%(asctime)s][%(levelname)s] %(message)s")
    list_handler.setFormatter(formatter)
    logging.getLogger().addHandler(list_handler)

    logging.info("Starting cadicalc version %s", config.version)
    logging.info("Some more logs")
    logging.info("Some more logs")
    logging.info("Some more logs")
    logging.info("Some more logs")
    logging.info("Some more logs")
    logging.info("Some more logs")

    engine.rootContext().setContextProperty("logModel", log_model)
    engine.load(str(resource.ResourceManager.instance()["gui/main"]))
    engine.addImportPath(str(resource.ResourceManager.instance()["gui/topbar"]))
    engine.addImportPath(str(resource.ResourceManager.instance()["gui/table"]))

    main_bridge = gui.MainBridge()
    topbar_bridge = gui.TopbarBridge()
    tablerow_bridge = gui.TableRowBridge()
    patient_data_model = table.PatientDataModel()
    chadsVascBridge = gui.ChadsVascBridge()
    bcnBioBridge = gui.BcnBioBridge()
    smartBridge = gui.SmartBridge()
    smart2Bridge = gui.Smart2Bridge()

    engine.rootContext().setContextProperty("mainBridge", main_bridge)
    engine.rootContext().setContextProperty("topbarBridge", topbar_bridge)
    engine.rootContext().setContextProperty("tableRowBridge", tablerow_bridge)
    engine.rootContext().setContextProperty("patientDataModel", patient_data_model)
    engine.rootContext().setContextProperty("chadsVascBridge", chadsVascBridge)
    engine.rootContext().setContextProperty("bcnBioBridge", bcnBioBridge)
    engine.rootContext().setContextProperty("smartBridge", smartBridge)
    engine.rootContext().setContextProperty("smart2Bridge", smart2Bridge)

    # load row data from parameters.toml
    parameters = None
    try:
        with open("parameters.toml", "r", encoding="utf-8") as file:
            parameters = cadicalc.patient.patient.Parameters.from_toml(toml.parse(file.read()))

    except FileNotFoundError:
        logging.warning("No parameters.toml file found.")
    if parameters is not None:
        patient_data_model.load_patient(
            cadicalc.patient.patient.Patient(parameters=parameters, name="Test Dummy")
        )

    # Add the patient data model to the resource manager
    resource.ResourceManager.instance().add_resource(
        "data/patientDataModel", resource.Resource(patient_data_model)
    )

    if not engine.rootObjects():
        sys.exit(-1)
    sys.exit(app.exec())


if __name__ == "__main__":
    config = cadicalc.config.Config()
    run_cadicalc(config)
