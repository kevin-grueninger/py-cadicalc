"""Shared fixtures for VGT testing."""

import logging
from typing import Any, Generator

import pytest
from pytestqt.qtbot import QtBot

import cadicalc.resource as resource
from cadicalc import gui
from cadicalc.app import App, create_gui_bridges
from cadicalc.config import Config
from cadicalc.file import import_patient_data
from cadicalc.gui import PatientDataModel
from cadicalc.gui.models import TableModel
from cadicalc.patient import Patient


@pytest.fixture(scope="session")
def vgt_config() -> Generator[Config, Any, None]:
    """Shared config fixture for VGT tests."""
    config = Config()
    assert config is not None
    with resource.ResourceManager.instance() as manager:
        # Register config
        manager.add_resource("config", resource.Resource(config))

    yield config


@pytest.fixture(scope="session")
def vgt_app(vgt_config: Config) -> Generator[App, Any, None]:
    """Shared app fixture for VGT tests with enhanced QML loading."""
    app = App.instance()
    if app is None:
        # for now use all bridges
        app = App(bridges=create_gui_bridges())
    assert app is not None

    # Register QML types BEFORE loading
    app.register_qml_types(gui.ScoreBridge, "Score")
    # app.register_qml_types(graph.BarGraphItem, "BarGraph")

    # Load the QML file and wait for it to actually finish loading
    app.load(str(resource.ResourceManager.instance()["gui/main"]))

    # Ensure clinical_data is available synchronously for Table.qml onCompleted
    import ujson

    from cadicalc.resource import Resource

    rm = resource.ResourceManager.instance()
    try:
        with open("resources/data/clinical_data.json", encoding="utf-8") as f:
            clinical_data = ujson.load(f)
        rm.add_resource("data/clinical_data", Resource(clinical_data))
    except Exception:
        pass

    # The critical fix: wait for QML loading to complete by checking root objects
    import time
    max_wait_time = 1.0  # 1 second maximum - if it takes longer, there's a real problem
    wait_interval = 0.05  # Check every 50ms
    elapsed = 0.0

    while elapsed < max_wait_time:
        # Check if QML loading is complete
        root_objects = app.engine.rootObjects()
        if root_objects and len(root_objects) > 0 and root_objects[0] is not None:
            # Also verify that critical context properties are accessible
            try:
                root_context = app.engine.rootContext()
                if (root_context and
                    root_context.contextProperty("translate") is not None and
                    root_context.contextProperty("mainBridge") is not None):
                    break  # QML is fully loaded and context properties are available
            except Exception:
                pass  # Continue waiting

        time.sleep(wait_interval)
        elapsed += wait_interval

    # If we reach here and still don't have root objects, there's a fundamental problem
    if elapsed >= max_wait_time:
        root_objects = app.engine.rootObjects()
        if not root_objects or root_objects[0] is None:
            raise RuntimeError(f"QML failed to load within {max_wait_time}s - check QML file and context properties")

    yield app

    # Cleanup after all tests in session
    if app is not None:
        App._instance = None
        try:
            app.app.quit()
        except Exception:
            pass


@pytest.fixture
def vgt_capture_logs() -> Generator[list[Any], Any, None]:
    """Capture logs fixture for VGT tests."""
    log_list = []
    handler = logging.StreamHandler()
    handler.setFormatter(logging.Formatter("[%(asctime)s][%(levelname)s] %(message)s"))
    # handler.setLevel(logging.NOTSET)
    handler.emit = lambda record: log_list.append(handler.format(record))
    logger = logging.getLogger()
    logger.addHandler(handler)
    yield log_list
    logger.removeHandler(hdlr=handler)


def load_patient(app: App) -> PatientDataModel:
    """Helper function to load patient data into the app."""
    patient_data_model = app.bridge("patientDataModel")
    assert isinstance(patient_data_model, PatientDataModel)
    patient_data = import_patient_data("./parameters.toml")  # type: ignore
    assert isinstance(patient_data, Patient)
    patient_data_model.load_patient(patient_data)
    return patient_data_model


@pytest.fixture
def loaded_table_model(vgt_app: App, qtbot: QtBot) -> TableModel:
    """Load and wait for clinical_data into the TableModel for GUI tests."""
    table_model = vgt_app.bridge("tableModel")
    table_model.load({})
    table_model.load_resource("data/clinical_data")
    qtbot.waitUntil(lambda: table_model.rowCount() > 0, timeout=100)
    return table_model
