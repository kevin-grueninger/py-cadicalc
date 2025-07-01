"""StyleBridge module for handling style loading and management.
This module bridges the QML styling system with Python.
"""

import logging
import os
from typing import Any

import tomlkit
from PySide6.QtCore import QObject, Signal, Slot

logger = logging.getLogger(__name__)


class StyleBridge(QObject):
    """Bridge between QML and Python for handling styles."""

    # Signals
    stylesChanged = Signal()
    themeChanged = Signal(str)

    def __init__(self, parent: QObject | None = None):
        """Initialize the StyleBridge."""
        super().__init__(parent)
        self._styles: dict[str, Any] = {}
        self._style_path: str = ""
        self._current_theme: str = "light"

    def load_styles(self, path: str | None = None) -> bool:
        """Load styles from a TOML file.

        Args:
            path: Path to the TOML file. If None, uses the default styles.toml.

        Returns:
            bool: True if styles were loaded successfully, False otherwise.
        """
        if path is None:
            # Use the default path relative to the application
            # This assumes styles.toml is in the root directory of the application
            path = os.path.join(
                os.path.dirname(os.path.dirname(os.path.dirname(__file__))), "styles.toml"
            )

        try:
            with open(path, "r", encoding="utf-8") as f:
                self._styles = tomlkit.parse(f.read())
            self._style_path = path

            # Get the active theme from the styles
            if "theme" in self._styles and "active" in self._styles["theme"]:
                self._current_theme = self._styles["theme"]["active"]

            logger.info(f"Loaded styles from {path} with theme '{self._current_theme}'")
            self.stylesChanged.emit()
            self.themeChanged.emit(self._current_theme)
            return True
        except Exception as e:
            logger.error(f"Error loading styles from {path}: {e}")
            return False

    @Slot(str, result=bool)  # type: ignore
    def set_theme(self, theme_name):
        """Set the current theme.

        Args:
            theme_name: The name of the theme to set.

        Returns:
            bool: True if the theme was set successfully, False otherwise.
        """
        if not self._styles:
            logger.error("Cannot set theme: No styles loaded")
            return False

        # Check if theme exists
        if theme_name != "light" and f"themes.{theme_name}" not in self._styles:
            logger.error(f"Theme '{theme_name}' not found in styles")
            return False

        # Update the theme in the TOML file
        try:
            self._current_theme = theme_name
            if "theme" in self._styles:
                self._styles["theme"]["active"] = theme_name

                # Save the updated styles back to the file
                with open(self._style_path, "w", encoding="utf-8") as f:
                    f.write(tomlkit.dumps(self._styles))

                logger.info(f"Set theme to '{theme_name}'")
                self.themeChanged.emit(theme_name)
                return True
        except Exception as e:
            logger.error(f"Error setting theme to '{theme_name}': {e}")
            return False

    @Slot(result=dict)
    def get_styles(self):
        """Get the current styles.

        Returns:
            dict: The current styles.
        """
        return self._styles

    @Slot(str, result=str)  # type: ignore
    def get_color(self, name: str):
        """Get a color value by name.

        Args:
            name: The name of the color.

        Returns:
            str: The color value, or an empty string if not found.
        """
        try:
            return self._styles.get("colors", {}).get(name, "")
        except Exception as e:
            logger.error(f"Error getting color {name}: {e}")
            return ""

    @Slot(str, result=int)  # type: ignore
    def get_dimension(self, name: str):
        """Get a dimension value by name.

        Args:
            name: The name of the dimension.

        Returns:
            int: The dimension value, or 0 if not found.
        """
        try:
            return self._styles.get("dimensions", {}).get(name, 0)
        except Exception as e:
            logger.error(f"Error getting dimension {name}: {e}")
            return 0

    @Slot(str, str, result=str)  # type: ignore
    def get_component_property(self, component: str, property_name: str):
        """Get a component property value.

        Args:
            component: The name of the component.
            property_name: The name of the property.

        Returns:
            str: The property value, or an empty string if not found.
        """
        try:
            return self._styles.get("components", {}).get(component, {}).get(property_name, "")
        except Exception as e:
            logger.error(f"Error getting component property {component}.{property_name}: {e}")
            return ""
