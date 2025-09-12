"""Safe object access utilities for VGT testing.

This module provides robust utilities for safely accessing QML objects
in tests, preventing RuntimeError: Internal C++ object already deleted.
"""

import logging
from typing import Callable, Optional

from PySide6.QtCore import QObject, Qt
from pytestqt.qtbot import QtBot

logger = logging.getLogger(__name__)


class SafeQMLAccess:
    """Safe access to QML objects with automatic validation and recovery."""

    def __init__(self, root: QObject, qtbot: QtBot):
        """Initialize safe QML access.

        Args:
            root: Root QML object
            qtbot: QtBot instance for waiting operations
        """
        self.root = root
        self.qtbot = qtbot
        self._object_cache: dict[str, QObject] = {}
        self._max_retries = 3
        self._base_delay = 50  # Base delay in ms for operations

    def is_object_valid(self, obj: Optional[QObject]) -> bool:
        """Check if a QML object is still valid and accessible.

        Args:
            obj: QML object to check

        Returns:
            True if object is valid and accessible, False otherwise
        """
        if obj is None:
            return False

        try:
            # Try to access a basic property - if object is deleted, this will raise RuntimeError
            obj.objectName()
            # Additional validation: check if object has parent
            # (indicates it's still in object tree)
            if hasattr(obj, "parent") and obj.parent() is None and obj != self.root:
                logger.debug("Object has no parent and is not root - may be orphaned")
                return False
            return True
        except RuntimeError as e:
            if "already deleted" in str(e):
                logger.debug(f"Object is deleted: {e}")
                return False
            # Re-raise unexpected RuntimeErrors
            raise
        except AttributeError:
            # Object doesn't have objectName() method
            return False
        except Exception as e:
            logger.warning(f"Unexpected error checking object validity: {e}")
            return False

    def find_object_safe(
        self,
        object_name: str,
        object_type: type = QObject,
        use_cache: bool = True,
        max_retries: Optional[int] = None,
    ) -> Optional[QObject]:
        """Safely find a QML object by name with caching and validation.

        Args:
            object_name: Name of the object to find
            object_type: Type of object to find (QObject or QQuickItem)
            use_cache: Whether to use cached objects
            max_retries: Maximum number of retries (defaults to instance setting)

        Returns:
            Found object or None if not found/invalid
        """
        if max_retries is None:
            max_retries = self._max_retries

        # Check cache first if enabled
        cached_obj = self._check_cache(object_name, use_cache)
        if cached_obj is not None:
            return cached_obj

        # Attempt to find object with retries
        return self._find_object_with_retries(object_name, object_type, use_cache, max_retries)

    def _check_cache(self, object_name: str, use_cache: bool) -> Optional[QObject]:
        """Check cache for valid object."""
        if not use_cache or object_name not in self._object_cache:
            return None

        cached_obj = self._object_cache[object_name]
        if self.is_object_valid(cached_obj):
            return cached_obj
        else:
            # Remove invalid cached object
            del self._object_cache[object_name]
            return None

    def _find_object_with_retries(
        self, object_name: str, object_type: type, use_cache: bool, max_retries: int
    ) -> Optional[QObject]:
        """Find object with retry logic."""
        for attempt in range(max_retries + 1):
            if not self._validate_root_object(attempt, max_retries):
                return None

            obj = self._attempt_find_object(object_name, object_type, use_cache)
            if obj is not None:
                return obj

            if attempt < max_retries:
                self.qtbot.wait(self._base_delay * (attempt + 1))

        return None

    def _validate_root_object(self, attempt: int, max_retries: int) -> bool:
        """Validate root object is still valid."""
        if self.is_object_valid(self.root):
            return True

        logger.error("Root object is invalid - cannot find child objects")
        if attempt < max_retries:
            self.qtbot.wait(self._base_delay * (attempt + 1))
        return False

    def _attempt_find_object(
        self, object_name: str, object_type: type, use_cache: bool
    ) -> Optional[QObject]:
        """Single attempt to find and validate object."""
        try:
            obj = self.root.findChild(
                object_type, object_name, Qt.FindChildOption.FindChildrenRecursively
            )

            if obj is not None and self.is_object_valid(obj):
                if use_cache:
                    self._object_cache[object_name] = obj
                return obj

        except Exception as e:
            logger.warning(f"Error finding object {object_name}: {e}")

        return None

    def get_property_safe(
        self, obj: Optional[QObject], property_name: str, default: Optional[object] = None
    ) -> Optional[object]:
        """Safely get a property from a QML object.

        Args:
            obj: QML object to get property from
            property_name: Name of the property
            default: Default value if property access fails

        Returns:
            Property value or default if access fails
        """
        if not self.is_object_valid(obj):
            logger.debug(f"Object invalid when getting property {property_name}")
            return default

        if obj is None:
            return default

        try:
            return obj.property(property_name)
        except RuntimeError as e:
            if "already deleted" in str(e):
                logger.debug(f"Object deleted when accessing property {property_name}: {e}")
            else:
                logger.warning(f"RuntimeError accessing property {property_name}: {e}")
            return default
        except Exception as e:
            logger.warning(f"Unexpected error accessing property {property_name}: {e}")
            return default

    def set_property_safe(self, obj: Optional[QObject], property_name: str, value: object) -> bool:
        """Safely set a property on a QML object.

        Args:
            obj: QML object to set property on
            property_name: Name of the property
            value: Value to set

        Returns:
            True if property was set successfully, False otherwise
        """
        if not self.is_object_valid(obj):
            logger.debug(f"Object invalid when setting property {property_name}")
            return False

        if obj is None:
            return False

        try:
            obj.setProperty(property_name, value)
            return True
        except RuntimeError as e:
            if "already deleted" in str(e):
                logger.debug(f"Object deleted when setting property {property_name}: {e}")
            else:
                logger.warning(f"RuntimeError setting property {property_name}: {e}")
            return False
        except Exception as e:
            logger.warning(f"Unexpected error setting property {property_name}: {e}")
            return False

    def invoke_method_safe(
        self, obj: Optional[QObject], method_name: str, add_delay: bool = True
    ) -> bool:
        """Safely invoke a method on a QML object.

        Args:
            obj: QML object to invoke method on
            method_name: Name of the method to invoke
            add_delay: Whether to add a small delay after method invocation

        Returns:
            True if method was invoked successfully, False otherwise
        """
        if not self.is_object_valid(obj):
            logger.debug(f"Object invalid when invoking method {method_name}")
            return False

        if obj is None:
            return False

        try:
            meta_object = obj.metaObject()
            if meta_object is None:
                logger.debug(f"No meta object for method {method_name}")
                return False

            success = meta_object.invokeMethod(obj, method_name)
            if not success:
                logger.debug(f"Failed to invoke method {method_name}")

            # Add small delay to prevent rapid-fire operations from overwhelming Qt
            if add_delay and success:
                self.qtbot.wait(self._base_delay)

            return success
        except RuntimeError as e:
            if "already deleted" in str(e):
                logger.debug(f"Object deleted when invoking method {method_name}: {e}")
            else:
                logger.warning(f"RuntimeError invoking method {method_name}: {e}")
            return False
        except Exception as e:
            logger.warning(f"Unexpected error invoking method {method_name}: {e}")
            return False

    def wait_for_condition_safe(
        self, condition_func: Callable[[], bool], timeout: int = 300
    ) -> bool:
        """Safely wait for a condition with automatic error handling.

        Args:
            condition_func: Function that returns True when condition is met
            timeout: Maximum time to wait in milliseconds

        Returns:
            True if condition was met, False if timeout or error
        """
        try:
            # Wrap condition function with exception handling
            def safe_condition() -> bool:
                try:
                    return condition_func()
                except RuntimeError as e:
                    if "already deleted" in str(e):
                        logger.debug(f"Object deleted during condition check: {e}")
                        return False
                    raise
                except Exception as e:
                    logger.debug(f"Error in condition check: {e}")
                    return False

            self.qtbot.waitUntil(safe_condition, timeout=timeout)
            return True
        except Exception as e:
            logger.debug(f"Timeout or error waiting for condition: {e}")
            return False

    def clear_cache(self) -> None:
        """Clear the object cache."""
        self._object_cache.clear()

    def wait_for_loader_ready(self, loader_name: str, timeout: int = 1000) -> bool:
        """Wait for a QML Loader to be in Ready state.

        Args:
            loader_name: Name of the loader object
            timeout: Maximum time to wait in milliseconds

        Returns:
            True if loader is ready, False if timeout or error
        """

        def loader_is_ready() -> bool:
            loader = self.find_object_safe(loader_name, use_cache=False)
            if loader is None:
                return False

            # Check if loader has status property and is Ready
            status = self.get_property_safe(loader, "status", -1)
            return status == 1  # Ready state

        return self.wait_for_condition_safe(loader_is_ready, timeout)

    def wait_for_source_change(
        self, loader_name: str, expected_source: str, timeout: int = 1000
    ) -> bool:
        """Wait for a loader's source to change to expected value.

        Args:
            loader_name: Name of the loader object
            expected_source: Expected source file name (can be partial match)
            timeout: Maximum time to wait in milliseconds

        Returns:
            True if source changed as expected, False if timeout or error
        """

        def source_matches() -> bool:
            loader = self.find_object_safe(loader_name, use_cache=False)
            if loader is None:
                return False

            source = self.get_property_safe(loader, "source", "")
            source_str = str(source) if source is not None else ""
            return expected_source in source_str

        return self.wait_for_condition_safe(source_matches, timeout)


def create_safe_qml_access(root: QObject, qtbot: QtBot) -> SafeQMLAccess:
    """Create a SafeQMLAccess instance for the given root and qtbot.

    Args:
        root: Root QML object
        qtbot: QtBot instance

    Returns:
        SafeQMLAccess instance
    """
    return SafeQMLAccess(root, qtbot)
