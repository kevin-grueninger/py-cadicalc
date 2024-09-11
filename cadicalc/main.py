import sys
from typing import Never

from PySide6.QtGui import QGuiApplication
from PySide6.QtQml import QQmlApplicationEngine

from cadicalc.config import Config
from cadicalc.gui.gui import MainBridge, TableRowBridge, TopbarBridge
from cadicalc.gui.table import PatientDataModel
from cadicalc.resource import ResourceManager


def run_cadicalc(config: Config) -> Never:

    app = QGuiApplication(sys.argv)
    engine = QQmlApplicationEngine()

    engine.load(ResourceManager.instance()["gui/main"])
    engine.addImportPath(ResourceManager.instance()["gui/topbar"])
    engine.addImportPath(ResourceManager.instance()["gui/table"])

    mainBridge = MainBridge()
    topbarBridge = TopbarBridge()
    tableRowBridge = TableRowBridge()
    patientDataModel = PatientDataModel()
    engine.rootContext().setContextProperty("mainBridge", mainBridge)
    engine.rootContext().setContextProperty("topbarBridge", topbarBridge)
    engine.rootContext().setContextProperty("tableRowBridge", tableRowBridge)
    engine.rootContext().setContextProperty("patientDataModel", patientDataModel)

    # load row data from parameters.csv
    with open("parameters.csv", "r", encoding="utf-8") as file:
        for line in file:
            segs = line.strip().split(",")
            name = segs[0]
            value = ", ".join(segs[1:])
            patientDataModel.add_row(name, value)

    # Add the patient data model to the resource manager
    ResourceManager.instance().add_resource("data/patientDataModel", patientDataModel)

    if not engine.rootObjects():
        sys.exit(-1)
    sys.exit(app.exec())


if __name__ == "__main__":
    config = Config()
    run_cadicalc(config)
