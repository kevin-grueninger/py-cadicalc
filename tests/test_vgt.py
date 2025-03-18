import logging
from typing import Any, Generator

import pytest
from PySide6.QtCore import QObject, Qt
from PySide6.QtQuick import QQuickItem, QQuickWindow

import cadicalc.resource as resource
from cadicalc import gui
from cadicalc.app import App, create_gui_bridges
from cadicalc.config import Config
from cadicalc.file import import_patient_data
from cadicalc.patient import Patient


@pytest.fixture(scope="session")
def config() -> Generator[Config, Any, None]:
    config = Config()
    assert config is not None
    with resource.ResourceManager.instance() as manager:
        # Register config
        manager.add_resource("config", resource.Resource(config))

    yield config


@pytest.fixture(scope="session")
def app(config: Config) -> Generator[App, Any, None]:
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
    patient_data = import_patient_data("./parameters.toml")  # type: ignore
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
        window,
        Qt.MouseButton.LeftButton,
        pos=button_clinical_data.boundingRect().center().toPoint(),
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


def test_change_language_button(app: App, capture_logs: list[Any], qtbot):
    """Test wether the language properly changes when the button is clicked."""
    # Ensure the root object is fully loaded
    root = app.engine.rootObjects()[0]
    qtbot.waitUntil(lambda: root is not None)
    # qtbot.addWindow(root)

    # Get the current language
    language = app.bridge("translate").language  # language according to the gui # type: ignore
    language_rm = resource.ResourceManager.instance()[
        "config"
    ].language  # language according to the resource manager # type: ignore

    # Entry conditions
    assert language is not None
    assert language_rm is not None
    assert language == language_rm

    # Ensure the root object is fully loaded
    root = app.engine.rootObjects()[0]
    qtbot.waitUntil(lambda: root is not None)

    # Get the window
    window = app.app.allWindows()[0]
    assert isinstance(window, QQuickWindow)

    # Get the button
    button = root.findChild(
        QObject, "selectLanguageButton", Qt.FindChildOption.FindChildrenRecursively
    )
    assert button is not None

    # Click the button to open the language selection dialog
    qtbot.mouseClick(
        window, Qt.MouseButton.LeftButton, pos=button.boundingRect().center().toPoint()
    )
    qtbot.wait(500)
    # Get the language selection dialog
    language_dialog = root.findChild(
        QObject, "languagePopup", Qt.FindChildOption.FindChildrenRecursively
    )
    assert language_dialog is not None
