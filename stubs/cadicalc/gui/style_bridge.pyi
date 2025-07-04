from typing import Any

from _typeshed import Incomplete

logger: Incomplete

class StyleBridge:
    """A bridge class for interfacing between Python and QML styles.

    This class provides a way to define and modify styles programmatically from Python
    and have those changes reflected in QML style objects.
    """
    def __init__(self) -> None:
        """Initialize the StyleBridge with default values."""
    def set_theme(self, theme: str) -> None:
        """Set the current theme.

        Args:
            theme: The theme name ("light" or "dark")
        """
    def get_color(self, color_name: str) -> str:
        """Get a color value by name.

        Args:
            color_name: The name of the color

        Returns:
            The color value as a string
        """
    def set_color(self, color_name: str, color_value: str) -> None:
        """Set a color value.

        Args:
            color_name: The name of the color
            color_value: The color value as a string
        """
    def get_metric(self, metric_name: str) -> Any:
        """Get a metric value by name.

        Args:
            metric_name: The name of the metric

        Returns:
            The metric value
        """
    def set_metric(self, metric_name: str, metric_value: Any) -> None:
        """Set a metric value.

        Args:
            metric_name: The name of the metric
            metric_value: The metric value
        """
    def get_component_style(self, component_name: str, style_property: str) -> Any:
        """Get a component style property.

        Args:
            component_name: The name of the component
            style_property: The name of the style property

        Returns:
            The style property value
        """
    def set_component_style(self, component_name: str, style_property: str, value: Any) -> None:
        """Set a component style property.

        Args:
            component_name: The name of the component
            style_property: The name of the style property
            value: The style property value
        """
    def get_current_theme(self) -> str:
        """Get the current theme.

        Returns:
            The current theme name
        """
    def export_to_qml(self) -> dict[str, Any]:
        """Export all style definitions for use in QML.

        Returns:
            A dictionary containing all style definitions
        """
