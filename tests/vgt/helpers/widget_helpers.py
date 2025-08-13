"""Widget helper functions for VGT testing.

This module provides utility functions for safely accessing QML widgets
in tests, with proper wait conditions and error handling.
"""

import logging
from typing import Optional

from PySide6.QtCore import QObject, Qt
from PySide6.QtQml import QQmlApplicationEngine
from pytestqt.qtbot import QtBot

logger = logging.getLogger(__name__)


def wait_for_widget(
    qtbot: QtBot,
    root: QObject,  # Accept QObject instead of QQuickItem for broader compatibility
    widget_name: str,
    timeout: int = 200  # Reduced from 3000ms to 200ms
) -> Optional[QObject]:
    """Wait for a specific widget to be available and return it.

    Args:
        qtbot: QtBot instance for waiting
        root: Root QML object to search in
        widget_name: Name of the widget to find
        timeout: Maximum time to wait in milliseconds

    Returns:
        The found widget or None if not found within timeout
    """
    def widget_available() -> bool:
        """Check if widget is available."""
        try:
            widget = root.findChild(
                QObject, widget_name, Qt.FindChildOption.FindChildrenRecursively
            )
            return widget is not None
        except Exception as e:
            logger.debug(f"Error checking widget {widget_name}: {e}")
            return False

    try:
        qtbot.waitUntil(widget_available, timeout=timeout)
        return root.findChild(
            QObject, widget_name, Qt.FindChildOption.FindChildrenRecursively
        )
    except Exception as e:
        logger.warning(f"Widget {widget_name} not available within {timeout}ms: {e}")
        return None


def safe_widget_access(
    qtbot: QtBot,
    root: QObject,  # Accept QObject instead of QQuickItem for broader compatibility
    widget_name: str,
    timeout: int = 200  # Reduced from 3000ms to 200ms
) -> Optional[QObject]:
    """Safely access a widget with proper error handling.

    Args:
        qtbot: QtBot instance for waiting
        root: Root QML object to search in
        widget_name: Name of the widget to find
        timeout: Maximum time to wait in milliseconds

    Returns:
        The found widget or None if not found
    """
    try:
        widget = wait_for_widget(qtbot, root, widget_name, timeout)
        if widget is None:
            logger.warning(f"Widget {widget_name} not found")
        return widget
    except Exception as e:
        logger.warning(f"Error accessing widget {widget_name}: {e}")
        return None


def wait_for_root_objects(
    qtbot: QtBot, engine: QQmlApplicationEngine, timeout: int = 500
) -> Optional[QObject]:
    """Wait for QML engine to have root objects available.

    Args:
        qtbot: QtBot instance for waiting
        engine: QML engine instance
        timeout: Maximum time to wait in milliseconds

    Returns:
        The first root object or None if not available within timeout
    """
    def root_objects_available() -> bool:
        """Check if root objects are available."""
        try:
            root_objects = engine.rootObjects()
            return len(root_objects) > 0 and root_objects[0] is not None
        except Exception as e:
            logger.debug(f"Error checking root objects: {e}")
            return False

    try:
        qtbot.waitUntil(root_objects_available, timeout=timeout)
        root_objects = engine.rootObjects()
        if root_objects:
            root_obj = root_objects[0]
            if hasattr(root_obj, 'findChild'):  # Duck typing check
                return root_obj  # type: ignore[return-value]
        return None
    except Exception as e:
        logger.warning(f"Root objects not available within {timeout}ms: {e}")
        return None


def wait_for_main_loader_ready(
    qtbot: QtBot,
    root: QObject,
    timeout: int = 500
) -> Optional[QObject]:
    """Wait for the main application loader to be ready with initial content.

    Args:
        qtbot: QtBot instance for waiting
        root: Root QML object to search in
        timeout: Maximum time to wait in milliseconds

    Returns:
        The mainLoader object if found and ready, None otherwise
    """
    def main_loader_ready() -> bool:
        """Check if main loader is ready."""
        try:
            # Look for mainLoader first (as per Main.qml)
            main_loader = root.findChild(
                QObject, "mainLoader", Qt.FindChildOption.FindChildrenRecursively
            )
            if main_loader is None:
                return False

            # Check if it has a source set
            source = main_loader.property("source")
            return source is not None and str(source) != ""
        except Exception as e:
            logger.debug(f"Error checking main loader: {e}")
            return False

    try:
        qtbot.waitUntil(main_loader_ready, timeout=timeout)
        return root.findChild(
            QObject, "mainLoader", Qt.FindChildOption.FindChildrenRecursively
        )
    except Exception as e:
        logger.warning(f"Main loader not ready within {timeout}ms: {e}")
        return None


def wait_for_qml_component_loaded(
    qtbot: QtBot,
    root: QObject,  # Accept QObject instead of QQuickItem for broader compatibility
    component_source: str,
    loader_name: str = "mainLoader",
    timeout: int = 300
) -> bool:
    """Wait for a QML component to be loaded in a Loader.

    Args:
        qtbot: QtBot instance for waiting
        root: Root QML object to search in
        component_source: Expected source file name (e.g., "Report.qml")
        loader_name: Name of the Loader component
        timeout: Maximum time to wait in milliseconds

    Returns:
        True if component is loaded, False otherwise
    """
    def component_loaded() -> bool:
        """Check if component is loaded."""
        try:
            loader = root.findChild(
                QObject, loader_name, Qt.FindChildOption.FindChildrenRecursively
            )
            if loader is None:
                return False
            source = loader.property("source")
            return source is not None and component_source in str(source)
        except Exception as e:
            logger.debug(f"Error checking component loading: {e}")
            return False

    try:
        qtbot.waitUntil(component_loaded, timeout=timeout)
        return True
    except Exception as e:
        logger.warning(f"Component {component_source} not loaded within {timeout}ms: {e}")
        return False


def debug_list_widgets(root: QObject) -> list[str]:
    """Debug function to list available widgets with names.
    
    Args:
        root: Root QML object to search from
        
    Returns:
        List of widget names found
    """
    found_widgets = []

    if root is None:
        return found_widgets

    try:
        # Get all QML objects recursively
        all_objects = root.findChildren(QObject)
        for obj in all_objects:
            try:
                object_name = obj.objectName()
                if object_name:
                    found_widgets.append(f"{object_name} ({type(obj).__name__})")
            except Exception:
                continue
    except Exception as e:
        logger.warning(f"Error in debug_list_widgets: {e}")

    return found_widgets


def invoke_qml_method(obj: QObject, method_name: str) -> bool:
    """Safely invoke a QML method on an object.

    Args:
        obj: QML object to invoke method on
        method_name: Name of the method to invoke

    Returns:
        True if method was invoked successfully, False otherwise
    """
    try:
        if obj is None:
            logger.warning(f"Cannot invoke {method_name} on None object")
            return False

        meta_object = obj.metaObject()
        if meta_object is None:
            logger.warning(f"No meta object for {method_name}")
            return False

        success = meta_object.invokeMethod(obj, method_name)
        if not success:
            logger.warning(f"Failed to invoke method {method_name}")
        return success
    except Exception as e:
        logger.warning(f"Error invoking method {method_name}: {e}")
        return False
