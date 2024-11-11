"""Main entry point for the application."""

import logging
import sys
from typing import Never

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

    def __init__(self, log_list: list[tuple[str, str]], log_model: log.LogModel):
        super().__init__()
        self.log_list = log_list
        self.log_model = log_model

    def emit(self, record: logging.LogRecord) -> None:
        """Store the log record in the list and notify the model."""
        log_entry = self.format(record)
        level = record.levelname
        self.log_list.append((level, log_entry))
        self.log_model.layoutChanged.emit()  # Notify the model that the data has changed


def run_cadicalc(config: cadicalc.config.Config) -> Never:
    """Run the cadicalc application."""
    app = QGuiApplication(sys.argv)
    engine = QQmlApplicationEngine()

    # Create a list to store log records
    log_list: list[tuple[str, str]] = []
    log_model = log.LogModel(log_list)
    list_handler = ListHandler(log_list, log_model)
    formatter = logging.Formatter("[%(asctime)s][%(levelname)s] %(message)s")
    list_handler.setFormatter(formatter)
    logging.getLogger().addHandler(list_handler)

    logging.info("Starting cadicalc version %s", config.version)

    engine.rootContext().setContextProperty("logModel", log_model)

    main_bridge = gui.MainBridge()
    topbar_bridge = gui.TopbarBridge()
    tablerow_bridge = gui.TableRowBridge()
    patient_data_model = table.PatientDataModel()
    chads_vasc_bridge = gui.ChadsVascBridge()
    bcn_bio_bridge = gui.BcnBioBridge()
    smart_bridge = gui.SmartBridge()
    smart2_bridge = gui.Smart2Bridge()
    create_patient_bridge = gui.CreatePatientBridge()
    validator_bridge = gui.ValidatorBridge()
    table_model = table.TableModel()  # Add TableModel instance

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


if __name__ == "__main__":
    config = cadicalc.config.Config()
    run_cadicalc(config)
