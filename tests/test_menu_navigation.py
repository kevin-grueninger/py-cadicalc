import logging
import sys
from typing import Any, Generator

import pytest
from PySide6.QtCore import QObject, QPoint, QRect, Qt
from PySide6.QtQuick import QQuickItem, QQuickWindow

import cadicalc.resource as resource
from cadicalc import gui
from cadicalc.__main__ import App, create_gui_bridges
from cadicalc.file import import_patient_data
from cadicalc.patient import Patient


@pytest.fixture(scope="session")
def app() -> Generator[App, Any, None]:
    app = App.instance()
    if App.instance() is None:
        # for now use all brdiges
        app = App(bridges=create_gui_bridges())
    assert app is not None
    app.load(str(resource.ResourceManager.instance()["gui/main"]))

    app.register_qml_types(gui.ScoreBridge, "Score")
    # app.register_qml_types(graph.BarGraphItem, "BarGraph")
    yield app


def load_patient(app: App) -> gui.PatientDataModel:
    patient_data_model = app.bridge("patientDataModel")
    assert isinstance(patient_data_model, gui.PatientDataModel)
    patient_data = import_patient_data("./parameters.toml")
    assert isinstance(patient_data, Patient)
    patient_data_model.load_patient(patient_data)
    return patient_data_model


@pytest.fixture
def capture_logs() -> Generator[list[Any], Any, None]:
    log_list = []
    handler = logging.StreamHandler()
    handler.setFormatter(logging.Formatter("[%(asctime)s][%(levelname)s] %(message)s"))
    handler.setLevel(logging.DEBUG)
    handler.emit = lambda record: log_list.append(handler.format(record))
    logging.getLogger().addHandler(handler)
    yield log_list
    logging.getLogger().removeHandler(hdlr=handler)


def test_navigation_patient_info_to_clinical_data(app, capture_logs, qtbot):
    patient_data_model = load_patient(app)
    initial_patient_data = patient_data_model.property("patientData")

    # Ensure the root object is fully loaded
    root = app.engine.rootObjects()[0]
    qtbot.waitUntil(lambda: root is not None)
    # qtbot.addWindow(root)

    # Navigate to PatientInfo
    button_patient_info = root.findChild(
        QObject, "patientInfoButton", Qt.FindChildOption.FindChildrenRecursively
    )
    assert button_patient_info is not None

    window = app.app.allWindows()[0]
    assert isinstance(window, QQuickWindow)

    patient_loader = root.findChild(
        QQuickItem, "patientLoader", Qt.FindChildOption.FindChildrenRecursively
    )
    assert patient_loader is not None

    qtbot.mouseClick(
        window, Qt.MouseButton.LeftButton, pos=button_patient_info.boundingRect().center().toPoint()
    )
    qtbot.waitUntil(lambda: patient_loader.property("source") == "PatientInfo.qml")

    # Navigate to Clinical Data
    button_clinical_data = root.findChild(
        QObject, "clinicalDataButton", Qt.FindChildOption.FindChildrenRecursively
    )
    qtbot.waitUntil(lambda: button_clinical_data is not None)
    qtbot.mouseClick(
        window, Qt.LeftButton, pos=button_clinical_data.boundingRect().center().toPoint()
    )
    # qtbot.waitUntil(lambda: patient_loader.property("source") == "Table.qml")
    qtbot.wait(500)
    # Navigate back to PatientInfo
    qtbot.mouseClick(
        window, Qt.MouseButton.LeftButton, pos=button_patient_info.boundingRect().center().toPoint()
    )
    qtbot.waitUntil(lambda: patient_loader.property("source") == "PatientInfo.qml")

    # Check if patient data is unchanged
    assert patient_data_model.property("patientData") == initial_patient_data
