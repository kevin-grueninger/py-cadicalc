import sys

from PySide6.QtCore import QUrl
from PySide6.QtQuick import QQuickView
from PySide6.QtWidgets import QApplication, QMainWindow, QWidget

from cadicalc import file
from cadicalc.gui import (
    BcnBioBridge,
    ChadsVascBridge,
    MainBridge,
    PatientDataModel,
    Smart2Bridge,
    SmartBridge,
)


def main() -> None:
    """Initialize and run the application with all necessary bridges and GUI components."""
    app = QApplication(sys.argv)
    window = QMainWindow()

    # Initialize the bare minimum of resources and variables
    main_bridge = MainBridge()
    chads_vasc_bridge = ChadsVascBridge()
    bcn_bio_bridge = BcnBioBridge()
    smart_bridge = SmartBridge()
    smart2_bridge = Smart2Bridge()
    patient_data = PatientDataModel(file.import_patient_data("1234.toml"))

    # Load QML file
    view = QQuickView()
    view.setSource(QUrl("resources/gui/TableRow.qml"))
    container = QWidget.createWindowContainer(view)
    container.setMinimumSize(800, 600)
    container.setMaximumSize(800, 600)

    # Set up main window properties
    window.setWindowTitle("CADI-CALC")
    window.setCentralWidget(container)
    window.setMinimumSize(800, 600)
    window.show()

    # Set the missing properties height and width

    view.setProperty("width", 800)
    view.setProperty("height", 600)
    view.setProperty("name", "Test")
    view.setProperty("value", "Value")
    view.rootContext().setContextProperty("mainBridge", main_bridge)
    view.rootContext().setContextProperty("chadsVascBridge", chads_vasc_bridge)
    view.rootContext().setContextProperty("bcnBioBridge", bcn_bio_bridge)
    view.rootContext().setContextProperty("smartBridge", smart_bridge)
    view.rootContext().setContextProperty("smart2Bridge", smart2_bridge)
    view.rootContext().setContextProperty("patientDataModel", patient_data)

    sys.exit(app.exec())


if __name__ == "__main__":
    main()
