# Centralized QML Styling System

## Introduction

This document serves as a guide to the centralized styling system implemented for the QML application. The styling system is designed to provide consistent visual appearance across all components, with proper theming support and component-specific styling definitions.

## Directory Structure

```
resources/gui/
  ├── Style.qml             # Singleton with all style definitions
  ├── ThemeSwitch.qml       # Component for switching themes
  ├── StyleDemo.qml         # Visual demo of all styled components
  ├── StyleSystemDocumentation.md # This documentation file
  ├── Button.qml        # Base button component with styling
  ├── TextField.qml     # Base text field component
  ├── CheckBox.qml      # Base checkbox component
  ├── RadioButton.qml   # Base radio button component
  ├── Boolean.qml       # Boolean selector component (yes/no)
  ├── MenuItem.qml      # Menu item component
  └── ComboBox.qml      # Combo box component
```

## Key Features

1. **Centralized Style Definitions**: All visual styles defined in one place
2. **Component-Specific Styling**: Each component type has its own style object
3. **Theme Support**: Light/dark theme switching with proper reactivity
4. **Python-QML Bridge**: Python backend can control and update styles
5. **Style Consistency**: Components use the same styling approach 
6. **Reusable Base Components**: Pre-styled components for common UI elements

## How to Use the Styling System

### 1. Using Style References in QML

```qml
Rectangle {
    color: Style.panel.backgroundColor
    border.color: Style.panel.borderColor
    border.width: Style.panel.borderWidth
    radius: Style.panel.borderRadius
}

Text {
    color: Style.textColor
    font {
        family: Style.fontFamily
        pixelSize: Style.fontSizeDefault
    }
}
```

### 2. Using Base Components

The styling system includes pre-styled base components that you can use directly:

```qml
import "." as Gui

Gui.Button {
    text: "Click Me"
    onClicked: {
        // Handle click
    }
}

Gui.TextField {
    placeholderText: "Enter text..."
}

Gui.CheckBox {
    text: "Check me"
    checked: false
}
```

### 3. Theme Switching

Add the theme switch component to your UI:

```qml
import "." as Gui

Gui.ThemeSwitch {
    darkMode: Style.currentTheme === "dark"
    onToggled: {
        Style.setTheme(darkMode ? "dark" : "light")
    }
}
```

## Style Structure

The `Style.qml` singleton organizes styling into:

1. **Global Properties**: Colors, fonts, metrics used throughout the app
2. **Component-Specific Objects**: Each UI component has its own style object
3. **Theme Support**: Methods for changing themes

## Advanced Usage

### Creating a Styled Component

```qml
// MyStyledComponent.qml
import QtQuick 2.15
import QtQuick.Controls 2.15
import "." as Gui

Rectangle {
    color: Style.panel.backgroundColor
    border.color: Style.panel.borderColor
    border.width: Style.panel.borderWidth
    radius: Style.panel.borderRadius
    
    ColumnLayout {
        spacing: Style.defaultMargin
        
        Text {
            text: "My Component"
            font.family: Style.fontFamily
            font.pixelSize: Style.fontSizeDefault
            color: Style.textColor
        }
        
        Gui.Button {
            text: "Click Me"
            isAccent: true
        }
    }
}
```

### Python Integration

The styling system can be controlled from Python using the `StyleBridge` class:

```python
from cadicalc.style_bridge import StyleBridge

# Create a style bridge instance
style_bridge = StyleBridge()

# Set theme
style_bridge.set_theme("dark")

# Get color values
background_color = style_bridge.get_color("backgroundColor")

# Export all styles for QML
all_styles = style_bridge.export_to_qml()
```

## Demonstration

To see all the styled components in action, run the StyleDemo.qml file:

```
StyleDemo.qml - A visual showcase of all styled components
```

## Best Practices

1. **Always use Style references**: Avoid hardcoding colors or metrics
2. **Use base components**: Use the pre-styled base components when possible
3. **Naming consistency**: Follow naming conventions for style properties
4. **Theme-aware components**: Make components respond to theme changes
5. **Test with both themes**: Ensure components look good in both light and dark themes
