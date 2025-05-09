# Styling System Documentation

## Overview

This document describes the centralized styling system implemented for the QML application. The styling system provides consistent visual appearance across all components, with proper theming support and component-specific styling definitions.

## Core Concepts

1. **Style Singleton**: All styles are defined in `Style.qml` as a singleton object
2. **Component-Based Organization**: Styles are organized by component type (button, textField, etc.)
3. **Theme Support**: Light/dark theme switching is supported via the `currentTheme` property
4. **Base Components**: Base components use the style system for consistent appearance

## Style.qml Structure

The Style singleton is organized as follows:

1. **Theme Management Properties**:
   - `currentTheme`: Current theme ("light" or "dark")
   - `themeChanged`: Signal emitted when theme changes
   - `setTheme(themeName)`: Method to change themes

2. **Global Colors and Metrics**:
   - Primary colors (`backgroundColor`, `primaryColor`, `accentColor`, etc.)
   - Text colors (`textColor`, `textColorDimmed`, etc.)
   - Sizing parameters (`defaultMargin`, `defaultPadding`, etc.)
   - Font definitions (`fontFamily`, `fontSizeDefault`, etc.)

3. **Component-Specific Style Objects**:
   Each component type has its own QtObject with relevant styling properties:
   - `button`: Button styling
   - `textField`: Text field styling
   - `checkbox`: Checkbox styling
   - `radioButton`: Radio button styling
   - `comboBox`: ComboBox styling
   - `panel`: Container panel styling
   - `menu`: Menu styling
   - `menuBar`: MenuBar styling 
   - And more...

## Usage

### In QML Files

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

### Base Components

The application includes base components that use the styling system:

1. **Button.qml**: Styled button component
2. **TextField.qml**: Styled text field component
3. **CheckBox.qml**: Styled checkbox component
4. **RadioButton.qml**: Styled radio button component
5. **Boolean.qml**: Styled boolean selector (yes/no)
6. **MenuItem.qml**: Styled menu item component
7. **ComboBox.qml**: Styled combo box component

## Theme Switching

The application supports theme switching via the `ThemeSwitch.qml` component. When the theme is changed:

1. `Style.setTheme(newTheme)` is called
2. The `themeChanged` signal is emitted
3. Components using style properties are automatically updated

## Benefits

1. **Consistency**: All components follow the same visual style
2. **Maintainability**: Style changes can be made in one place
3. **Flexibility**: Easy to adapt to new design requirements
4. **Theme Support**: Light/dark theme switching without component changes

## Example

```qml
// In a component file
import QtQuick 2.15
import QtQuick.Controls 2.15
import QtQuick.Layouts 2.15
import "." as Gui

Rectangle {
    color: Style.panel.backgroundColor
    border.color: Style.panel.borderColor
    border.width: Style.panel.borderWidth
    radius: Style.panel.borderRadius
    
    ColumnLayout {
        spacing: Style.defaultMargin
        
        TText {
            key: "k_some_label"
            font.bold: true
            color: Style.textColor
        }
        
        Gui.TextField {
            Layout.fillWidth: true
            placeholderText: "Enter text..."
        }
        
        Gui.Button {
            text: "Submit"
            isAccent: true
        }
    }
}
```

## Further Development

To extend the styling system:

1. Add new component-specific style objects to `Style.qml`
2. Create new base components using the style system
3. Update existing components to use style references
4. Add theme-specific color variations if needed
