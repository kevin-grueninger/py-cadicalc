"""Main entry point for the application."""

import sys
from typing import Never

from PySide6.QtGui import QGuiApplication
from PySide6.QtQml import QQmlApplicationEngine

from cadicalc.config import Config
from cadicalc.gui.gui import MainBridge, TableRowBridge, TopbarBridge
from cadicalc.gui.table import PatientDataModel
from cadicalc.resource import ResourceManager


def run_cadicalc(config: Config) -> Never:
    """Run the cadicalc application."""
    app = QGuiApplication(sys.argv)
    engine = QQmlApplicationEngine()

    engine.load(ResourceManager.instance()["gui/main"])
    engine.addImportPath(ResourceManager.instance()["gui/topbar"])
    engine.addImportPath(ResourceManager.instance()["gui/table"])

    main_bridge = MainBridge()
    topbar_bridge = TopbarBridge()
    tablerow_bridge = TableRowBridge()
    patient_data_model = PatientDataModel()
    engine.rootContext().setContextProperty("mainBridge", main_bridge)
    engine.rootContext().setContextProperty("topbarBridge", topbar_bridge)
    engine.rootContext().setContextProperty("tableRowBridge", tablerow_bridge)
    engine.rootContext().setContextProperty("patientDataModel", patient_data_model)

    # load row data from parameters.csv
    with open("parameters.csv", "r", encoding="utf-8") as file:
        for line in file:
            segs = line.strip().split(",")
            name = segs[0]
            value = ", ".join(segs[1:])
            patient_data_model.add_row(name, value)

    # Add the patient data model to the resource manager
    ResourceManager.instance().add_resource("data/patientDataModel", patient_data_model)

    if not engine.rootObjects():
        sys.exit(-1)
    sys.exit(app.exec())


if __name__ == "__main__":
    config = Config()
    run_cadicalc(config)
