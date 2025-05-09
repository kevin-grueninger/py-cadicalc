// textField.qml - A styled text field component
import QtQuick 2.15
import QtQuick.Controls 2.15
import "." as Gui
import "../"

TextField {
    id: textField
    
    // Use style properties
    height: Style.textField.height
    implicitWidth: 200
    
    // Custom properties
    property bool hasError: false
    
    // Set default font
    font {
        family: Style.fontFamily
        pixelSize: Style.fontSizeDefault
    }
    
    // Style based on state
    background: Rectangle {
        anchors.fill: parent
        color: {
            if (!textField.enabled) {
                return Style.textField.backgroundColorDisabled;
            } else if (textField.pressed) {
                return Style.textField.backgroundColorPressed;
            } else {
                return Style.textField.backgroundColor;
            }
        }
        
        border {
            width: Style.textField.borderWidth
            color: {
                if (textField.hasError) {
                    return Style.textField.borderColorError;
                } else if (!textField.enabled) {
                    return Style.textField.borderColorDisabled;
                } else if (textField.activeFocus) {
                    return Style.textField.borderColorFocus;
                } else if (textField.hovered) {
                    return Style.textField.borderColorHover;
                } else {
                    return Style.textField.borderColor;
                }
            }
        }
        
        radius: Style.textField.borderRadius
    }
    
    // Placeholder text styling
    placeholderTextColor: Style.textField.placeholderColor
    
    // Text color based on enabled state
    color: enabled ? Style.textField.textColor : Style.textField.textColorDisabled
    
    // Selection color
    selectionColor: Style.textField.selectionColor
    
    // Add padding
    leftPadding: Style.defaultPadding
    rightPadding: Style.defaultPadding
    
    // Input validation (optional)
    property var validator: null
    
    // Validation function (can be overridden)
    function validate() {
        if (validator) {
            return validator(text);
        }
        return true;
    }
    
    // Run validation on text change
    onTextChanged: {
        if (validator) {
            hasError = !validate();
        }
    }
}
