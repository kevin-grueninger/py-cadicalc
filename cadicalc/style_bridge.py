from typing import Optional, Dict, Any, List
import logging

logger = logging.getLogger(__name__)

class StyleBridge:
    """
    A bridge class for interfacing between Python and QML styles.

    This class provides a way to define and modify styles programmatically from Python
    and have those changes reflected in QML style objects.
    """

    def __init__(self):
        """Initialize the StyleBridge with default values."""
        self._theme: str = "light"
        self._color_palette: Dict[str, str] = self._get_default_color_palette()
        self._metrics: Dict[str, Any] = self._get_default_metrics()
        self._component_styles: Dict[str, Dict[str, Any]] = {}
        self._initialize_component_styles()
        logger.info(f"StyleBridge initialized with theme '{self._theme}'")

    def _get_default_color_palette(self) -> Dict[str, str]:
        """Get the default color palette values."""
        return {
            "backgroundColor": "#ffffff",
            "primaryColor": "#333333",
            "accentColor": "#0078d7",
            "secondaryColor": "#00a5a5",
            "panelBackgroundColor": "#f5f5f5",
            "fieldBackgroundColor": "#f8f8f8",
            "borderColor": "#cccccc",
            "textColor": "#333333",
            "textColorDimmed": "#777777",
            "highlightColor": "#e6f2ff",
        }

    def _get_default_metrics(self) -> Dict[str, Any]:
        """Get the default metrics values."""
        return {
            "borderWidth": 1,
            "borderRadius": 4,
            "defaultMargin": 8,
            "defaultPadding": 10,
            "largeMargin": 16,
            "largePadding": 16,
            "smallMargin": 4,
            "smallPadding": 4,
            "fontSizeSmall": 10,
            "fontSizeDefault": 12,
            "fontSizeLarge": 16,
            "fontSizeHeader": 20,
            "inputFieldHeight": 30,
            "buttonHeight": 32,
        }
    
    def _initialize_component_styles(self) -> None:
        """Initialize component-specific styles."""
        # Button style
        self._component_styles["button"] = {
            "backgroundColor": self._color_palette["fieldBackgroundColor"],
            "textColor": self._color_palette["textColor"],
            "borderColor": self._color_palette["borderColor"],
            "borderWidth": self._metrics["borderWidth"],
            "borderRadius": self._metrics["borderRadius"],
            "accentBackgroundColor": self._color_palette["accentColor"],
            "accentTextColor": "#ffffff",
        }
        
        # TextField style
        self._component_styles["textField"] = {
            "backgroundColor": self._color_palette["fieldBackgroundColor"],
            "textColor": self._color_palette["textColor"],
            "borderColor": self._color_palette["borderColor"],
            "borderWidth": self._metrics["borderWidth"],
            "borderRadius": self._metrics["borderRadius"],
            "placeholderColor": "#999999",
        }
        
        # Panel style
        self._component_styles["panel"] = {
            "backgroundColor": self._color_palette["panelBackgroundColor"],
            "borderColor": self._color_palette["borderColor"],
            "borderWidth": self._metrics["borderWidth"],
            "borderRadius": self._metrics["borderRadius"],
        }
    
    def set_theme(self, theme: str) -> None:
        """
        Set the current theme.
        
        Args:
            theme: The theme name ("light" or "dark")
        """
        if theme not in ["light", "dark"]:
            raise ValueError("Theme must be 'light' or 'dark'")
        
        self._theme = theme
        
        # Update color palette based on theme
        if theme == "dark":
            self._color_palette.update({
                "backgroundColor": "#333333",
                "primaryColor": "#f0f0f0",
                "accentColor": "#209ce9",
                "panelBackgroundColor": "#444444",
                "fieldBackgroundColor": "#555555",
                "borderColor": "#666666",
                "textColor": "#f0f0f0",
                "textColorDimmed": "#cccccc",
                "highlightColor": "#1e4976",
            })
        else:
            self._color_palette = self._get_default_color_palette()
        
        # Reinitialize component styles with updated colors
        self._initialize_component_styles()
    
    def get_color(self, color_name: str) -> str:
        """
        Get a color value by name.
        
        Args:
            color_name: The name of the color
            
        Returns:
            The color value as a string
        """
        return self._color_palette.get(color_name, "#000000")
    
    def set_color(self, color_name: str, color_value: str) -> None:
        """
        Set a color value.
        
        Args:
            color_name: The name of the color
            color_value: The color value as a string
        """
        self._color_palette[color_name] = color_value
        
        # Update component styles that use this color
        self._initialize_component_styles()
    
    def get_metric(self, metric_name: str) -> Any:
        """
        Get a metric value by name.
        
        Args:
            metric_name: The name of the metric
            
        Returns:
            The metric value
        """
        return self._metrics.get(metric_name, 0)
    
    def set_metric(self, metric_name: str, metric_value: Any) -> None:
        """
        Set a metric value.
        
        Args:
            metric_name: The name of the metric
            metric_value: The metric value
        """
        self._metrics[metric_name] = metric_value
        
        # Update component styles that use this metric
        self._initialize_component_styles()
    
    def get_component_style(self, component_name: str, style_property: str) -> Any:
        """
        Get a component style property.
        
        Args:
            component_name: The name of the component
            style_property: The name of the style property
            
        Returns:
            The style property value
        """
        component_style = self._component_styles.get(component_name, {})
        return component_style.get(style_property, None)
    
    def set_component_style(self, component_name: str, style_property: str, value: Any) -> None:
        """
        Set a component style property.
        
        Args:
            component_name: The name of the component
            style_property: The name of the style property
            value: The style property value
        """
        if component_name not in self._component_styles:
            self._component_styles[component_name] = {}
        
        self._component_styles[component_name][style_property] = value
    
    def get_current_theme(self) -> str:
        """
        Get the current theme.
        
        Returns:
            The current theme name
        """
        return self._theme
      def export_to_qml(self) -> Dict[str, Any]:
        """
        Export all style definitions for use in QML.
        
        Returns:
            A dictionary containing all style definitions
        """
        export_data = {
            "theme": self._theme,
            "colors": self._color_palette,
            "metrics": self._metrics,
            "components": self._component_styles
        }
        return export_data
