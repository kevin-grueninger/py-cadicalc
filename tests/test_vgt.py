import logging
from typing import Any, Generator

import pytest
from PySide6.QtCore import QCoreApplication, QMimeData, QObject, Qt, QUrl
from PySide6.QtGui import QDrag, QDropEvent
from PySide6.QtQuick import QQuickItem, QQuickWindow

import cadicalc.resource as resource
from cadicalc import gui
from cadicalc.app import App, create_gui_bridges
from cadicalc.config import Config
from cadicalc.file import import_patient_data
from cadicalc.gui import PatientDataModel  # Updated import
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
        # for now use all brdges
        app = App(bridges=create_gui_bridges())
    assert app is not None
    app.load(str(resource.ResourceManager.instance()["gui/main"]))
    app.register_qml_types(gui.ScoreBridge, "Score")
    # app.register_qml_types(graph.BarGraphItem, "BarGraph")
    yield app


def load_patient(app: App) -> PatientDataModel:
    patient_data_model = app.bridge("patientDataModel")
    assert isinstance(patient_data_model, PatientDataModel)
    patient_data = import_patient_data("./parameters.toml")  # type: ignore
    assert isinstance(patient_data, Patient)
    patient_data_model.load_patient(patient_data)
    return patient_data_model


@pytest.fixture
def capture_logs() -> Generator[list[Any], Any, None]:
    log_list = []
    handler = logging.StreamHandler()
    handler.setFormatter(logging.Formatter("[%(asctime)s][%(levelname)s] %(message)s"))
    # handler.setLevel(logging.NOTSET)
    handler.emit = lambda record: log_list.append(handler.format(record))
    logger = logging.getLogger()
    logger.addHandler(handler)
    yield log_list
    logger.removeHandler(hdlr=handler)


@pytest.mark.gui
def test_navigation_patient_info_to_clinical_data(app: App, capture_logs: list[Any], qtbot):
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
    assert button_clinical_data is not None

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


@pytest.mark.gui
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


@pytest.mark.gui
def test_patient_info_component(app: App, capture_logs: list[Any], qtbot) -> None:
    """Test wether the patient info component loads and displays info correcntly."""
    # Ensure the root object is fully loaded
    root = app.engine.rootObjects()[0]
    qtbot.waitUntil(lambda: root is not None)  # Assert there is no patient loaded
    patient_data_model = app.bridge("patientDataModel")
    assert isinstance(patient_data_model, PatientDataModel)

    # FIXME: At the moment we share the session with the other tests so we need to reset the patient data model manually
    patient_data_model.reset()  #

    assert patient_data_model._patient is None
    assert len(patient_data_model._keys) == 0
    assert patient_data_model._score is None

    # Get the window
    window = app.app.allWindows()[0]
    assert isinstance(window, QQuickWindow)

    # Load the patient # TODO figure out how to load patient data by the menu and by drag and drop
    patient_data = import_patient_data("./parameters.toml")  # type: ignore # TODO replace with patient data generator
    assert isinstance(patient_data, Patient)
    patient_data_model.load_patient(patient_data)

    # Get the patient info component
    patient_info = root.findChild(
        QObject, "patientInfoColumn", Qt.FindChildOption.FindChildrenRecursively
    )
    assert patient_info is not None
    assert patient_info.property("name") == patient_data.name
    assert int(patient_info.property("age")) == patient_data.age()
    assert patient_info.property("gender") == patient_data.parameters.sex.value
    assert patient_info.property("dob") == patient_data.parameters.dob.isoformat()
    assert patient_info.property("weight") == f"{patient_data.parameters.weight} kg"


@pytest.mark.gui
def test_patient_info_drop_file(app: App, capture_logs: list[Any], qtbot) -> None:
    """Test whether dropping a file on the patient info component loads a patient."""
    # Ensure the root object is fully loaded

    # TODO find out how to emit signals
    pytest.skip("Not implemented yet")

    root = app.engine.rootObjects()[0]
    qtbot.waitUntil(lambda: root is not None)

    # Reset patient data model to ensure no patient is loaded
    patient_data_model = app.bridge("patientDataModel")
    assert isinstance(patient_data_model, gui.PatientDataModel)
    patient_data_model.reset()
    assert patient_data_model._patient is None
    assert not patient_data_model.is_loaded

    # Get the window
    window = app.app.allWindows()[0]
    assert isinstance(window, QQuickWindow)

    # Navigate to PatientInfo
    button_patient_info = root.findChild(
        QObject, "patientInfoButton", Qt.FindChildOption.FindChildrenRecursively
    )
    assert button_patient_info is not None

    qtbot.mouseClick(
        window, Qt.MouseButton.LeftButton, pos=button_patient_info.boundingRect().center().toPoint()
    )

    patient_loader = root.findChild(
        QQuickItem, "patientLoader", Qt.FindChildOption.FindChildrenRecursively
    )
    assert patient_loader is not None
    qtbot.waitUntil(lambda: patient_loader.property("source") == "PatientInfo.qml")

    # Find the drop area in the patient info component
    drop_area = root.findChild(QObject, "fileDropArea", Qt.FindChildOption.FindChildrenRecursively)
    assert drop_area is not None

    # Create file URL and simulate drop
    file_url = QUrl.fromLocalFile("./parameters.toml")

    mime_data = QMimeData()
    mime_data.setUrls([file_url])

    logging.info(f"Drop data: {mime_data}")

    drag = QDrag(drop_area)
    drag.setMimeData(mime_data)

    # Simulate the drop event
    pos = drop_area.boundingRect().center().toPoint()

    logging.info(f"Drop position: {pos}")

    drop_event = QDropEvent(
        pos,
        Qt.DropAction.CopyAction,
        mime_data,
        Qt.MouseButton.LeftButton,
        Qt.KeyboardModifier.NoModifier,
    )

    logging.info(f"Drop event: {drop_event}")

    QCoreApplication.sendEvent(drop_area, drop_event)
    logging.info(f"Drop event accepted: {drop_event.isAccepted()}")

    # Wait for the patient to be loaded
    qtbot.waitUntil(lambda: patient_data_model.is_loaded)

    # Verify that patient is loaded
    assert patient_data_model._patient is not None

    # Check if patient info is displayed correctly
    patient_info = root.findChild(
        QObject, "patientInfoColumn", Qt.FindChildOption.FindChildrenRecursively
    )
    assert patient_info is not None
    assert patient_info.property("name") == patient_data_model._patient.name
    assert int(patient_info.property("age")) == patient_data_model._patient.age()
    assert patient_info.property("gender") == patient_data_model._patient.parameters.sex.value
    assert patient_info.property("dob") == patient_data_model._patient.parameters.dob.isoformat()
    assert patient_info.property("weight") == f"{patient_data_model._patient.parameters.weight} kg"
