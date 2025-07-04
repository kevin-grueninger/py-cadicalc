from _typeshed import Incomplete
from PySide6.QtCore import QObject

logger: Incomplete

class StyleBridge(QObject):
    """Bridge between QML and Python for handling styles."""

    stylesChanged: Incomplete
    themeChanged: Incomplete
    def __init__(self, parent: QObject | None = None) -> None:
        """Initialize the StyleBridge."""
    def load_styles(self, path: str | None = None) -> bool:
        """Load styles from a TOML file.

        Args:
            path: Path to the TOML file. If None, uses the default styles.toml.

        Returns:
            bool: True if styles were loaded successfully, False otherwise.
        """
    def set_theme(self, theme_name):
        """Set the current theme.

        Args:
            theme_name: The name of the theme to set.

        Returns:
            bool: True if the theme was set successfully, False otherwise.
        """
    def get_styles(self):
        """Get the current styles.

        Returns:
            dict: The current styles.
        """
    def get_color(self, name: str):
        """Get a color value by name.

        Args:
            name: The name of the color.

        Returns:
            str: The color value, or an empty string if not found.
        """
    def get_dimension(self, name: str):
        """Get a dimension value by name.

        Args:
            name: The name of the dimension.

        Returns:
            int: The dimension value, or 0 if not found.
        """
    def get_component_property(self, component: str, property_name: str):
        """Get a component property value.

        Args:
            component: The name of the component.
            property_name: The name of the property.

        Returns:
            str: The property value, or an empty string if not found.
        """
