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
def vgt_app(vgt_config: Config, qt_session_app) -> Generator[App, Any, None]:
    """Shared app fixture for VGT tests with enhanced QML loading.
    
    NOTE: Changed to session scope to prevent Qt cleanup crashes on Windows.
    Multiple app creations/destructions cause access violations in Qt on Windows.
    """
    # Reset the App singleton to allow creation of session-scoped instance
    # This is necessary if a previous test session left the instance set
    App._instance = None
    
    # Create a single app instance for the entire test session
    app = App(bridges=create_gui_bridges())
    assert app is not None

    # Register QML types BEFORE loading
    app.register_qml_types(gui.ScoreBridge, "Score")

    # Load the QML file and wait for it to actually finish loading
    app.load(str(resource.ResourceManager.instance()["gui/main"]))

    # Ensure clinical_data is available synchronously for Table.qml onCompleted
    _setup_clinical_data()

    # Wait for QML loading to complete
    _wait_for_qml_ready(app)

    yield app

    # Minimal cleanup for session-scoped fixture to avoid Windows Qt crashes
    _cleanup_vgt_app_session(app)


def _setup_clinical_data() -> None:
    """Set up clinical data resource for tests."""
    import ujson

    from cadicalc.resource import Resource

    rm = resource.ResourceManager.instance()
    try:
        with open("resources/data/clinical_data.json", encoding="utf-8") as f:
            clinical_data = ujson.load(f)
        rm.add_resource("data/clinical_data", Resource(clinical_data))
    except Exception:
        pass


def _wait_for_qml_ready(app: App) -> None:
    """Wait for QML application to be fully loaded and ready."""
    import time

    max_wait_time = 2.0  # Increased timeout for function-scoped apps
    wait_interval = 0.05  # Check every 50ms
    elapsed = 0.0

    while elapsed < max_wait_time:
        if _is_qml_ready(app):
            break
        time.sleep(wait_interval)
        elapsed += wait_interval

    # If we reach here and still don't have root objects, there's a fundamental problem
    if elapsed >= max_wait_time:
        root_objects = app.engine.rootObjects()
        if not root_objects or root_objects[0] is None:
            raise RuntimeError(
                f"QML failed to load within {max_wait_time}s - "
                "check QML file and context properties"
            )


def _is_qml_ready(app: App) -> bool:
    """Check if QML application is fully ready."""
    root_objects = app.engine.rootObjects()
    if not root_objects or len(root_objects) == 0 or root_objects[0] is None:
        return False

    # Also verify that critical context properties are accessible
    try:
        root_context = app.engine.rootContext()
        return (
            root_context
            and root_context.contextProperty("translate") is not None
            and root_context.contextProperty("mainBridge") is not None
        )
    except Exception:
        return False


def _cleanup_vgt_app_session(app: App) -> None:
    """Minimal cleanup for session-scoped VGT app to avoid Windows Qt crashes.
    
    For session-scoped fixtures, we want minimal cleanup to avoid Qt access violations.
    The QApplication will be cleaned up by the qt_session_app fixture.
    """
    if app is None:
        return

    import logging
    import platform

    logger = logging.getLogger(__name__)

    try:
        # Only clear the component cache, nothing else
        if hasattr(app, "engine") and app.engine is not None:
            try:
                app.engine.clearComponentCache()
            except Exception:
                pass  # Ignore errors during cleanup

        # On non-Windows, we can process events one more time
        if platform.system() != "Windows":
            if hasattr(app, "app") and app.app is not None:
                try:
                    app.app.processEvents()
                except Exception:
                    pass

        # Reset the singleton instance so it can be recreated in next test session
        App._instance = None

    except Exception as e:
        logger.warning(f"Error during session app cleanup: {e}")
    # DO NOT call app.app.quit() for session-scoped fixture to avoid Qt crashes


def _cleanup_vgt_app(app: App) -> None:
    """Clean up VGT app instance with comprehensive resource cleanup."""
    if app is None:
        return

    import gc
    import logging
    import platform

    logger = logging.getLogger(__name__)

    try:
        # Clear QML engine cache
        app.engine.clearComponentCache()

        # Disconnect all signals to prevent lingering connections
        # (warnings expected if no connections)
        try:
            app.engine.objectCreated.disconnect()
            app.engine.warnings.disconnect()
        except (RuntimeError, TypeError, AttributeError):
            pass  # Signals may not be connected

        # Clear root objects
        root_objects = app.engine.rootObjects()
        for obj in root_objects:
            try:
                if obj is not None and hasattr(obj, "deleteLater"):
                    obj.deleteLater()
            except RuntimeError:
                pass  # Object already deleted

        # Reset the app instance
        App._instance = None

        # Process events to ensure cleanup before garbage collection
        if hasattr(app, "app") and app.app is not None:
            try:
                app.app.processEvents()
                # Give more time for Qt cleanup on Windows
                if platform.system() == "Windows":
                    import time

                    time.sleep(0.01)  # 10ms delay for Windows Qt cleanup
                    app.app.processEvents()  # Process again after delay
            except Exception:
                pass

        # Skip forced garbage collection on Windows to prevent access violations
        if platform.system() != "Windows":
            gc.collect()

    except Exception as e:
        logger.warning(f"Error during app cleanup: {e}")
    finally:
        # Always try to quit the app
        try:
            if hasattr(app, "app") and app.app is not None:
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


@pytest.fixture(scope="function")
def vgt_test_isolation(vgt_app: App) -> Generator[None, Any, None]:
    """Reset VGT app state between tests to ensure isolation.
    
    Since vgt_app is session-scoped, we need to manually reset state between tests
    to prevent test interference. This fixture must be explicitly requested by tests
    that need it (not autouse to avoid affecting non-VGT tests).
    """
    # Cleanup before test
    try:
        # Clear QML component cache before each test
        if hasattr(vgt_app, "engine") and vgt_app.engine is not None:
            vgt_app.engine.clearComponentCache()

        # Process any pending events
        if hasattr(vgt_app, "app") and vgt_app.app is not None:
            vgt_app.app.processEvents()
    except Exception:
        pass  # Ignore errors during pre-test cleanup

    yield

    # Cleanup after test
    try:
        # Process events after test to clean up any pending operations
        if hasattr(vgt_app, "app") and vgt_app.app is not None:
            vgt_app.app.processEvents()
    except Exception:
        pass  # Ignore errors during post-test cleanup


@pytest.fixture
def loaded_table_model(vgt_app: App, qtbot: QtBot) -> TableModel:
    """Load and wait for clinical_data into the TableModel for GUI tests."""
    table_model = vgt_app.bridge("tableModel")
    assert table_model is not None, "TableModel bridge should be available"
    assert isinstance(table_model, TableModel), "Should be TableModel instance"

    # Clear any existing data
    if hasattr(table_model, "load"):
        table_model.load({})
    if hasattr(table_model, "load_resource"):
        table_model.load_resource("data/clinical_data")
        qtbot.waitUntil(lambda: getattr(table_model, "rowCount", lambda: 0)() > 0, timeout=10)
    return table_model
