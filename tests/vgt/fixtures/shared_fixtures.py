"""Shared fixtures for VGT testing."""

import logging
from typing import Any, Generator

import pytest

import cadicalc.resource as resource
from cadicalc import gui
from cadicalc.app import App, create_gui_bridges
from cadicalc.config import Config
from cadicalc.file import import_patient_data
from cadicalc.gui import PatientDataModel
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
    """Shared app fixture for VGT tests."""
    app = App.instance()
    if app is None:
        # for now use all bridges
        app = App(bridges=create_gui_bridges())
    assert app is not None
    app.load(str(resource.ResourceManager.instance()["gui/main"]))
    app.register_qml_types(gui.ScoreBridge, "Score")
    # app.register_qml_types(graph.BarGraphItem, "BarGraph")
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
