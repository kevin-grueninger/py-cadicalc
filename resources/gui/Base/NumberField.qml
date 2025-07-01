import Gui 1.0
import QtQuick 2.15
import QtQuick.Controls 2.15

// A TextField specialized for numeric input with validation
TextField {
    id: internalNumberField

    property bool hasError: false
    property int decimalPlaces: 0  // 0 for integers, >0 for decimal numbers
    property real minValue: Number.NEGATIVE_INFINITY
    property real maxValue: Number.POSITIVE_INFINITY
    
    signal valueEdited(var value)

    // Use global style directly
    height: Style.inputFieldHeight
    implicitWidth: 200
    // Placeholder text styling
    placeholderTextColor: Style.textColorDisabled
    // Text color based on enabled state
    color: enabled ? Style.textColor : Style.textColorDisabled
    // Selection color
    selectionColor: Style.highlightColor
    // Add padding
    leftPadding: Style.defaultPadding
    rightPadding: Style.defaultPadding

    // Set default font
    font {
        family: Style.fontFamily
        pixelSize: Style.fontSizeDefault
    }
    
    horizontalAlignment: TextInput.AlignRight

    // Only allow numerical input
    validator: DoubleValidator {
        notation: DoubleValidator.StandardNotation
        decimals: decimalPlaces > 0 ? decimalPlaces : 0
        bottom: minValue
        top: maxValue
    }

    // Input handling
    onTextChanged: {
        if (text === "" || text === "-" || text === ".") return;
        
        var numValue = parseFloat(text);
        
        // Check if the value is a valid number
        if (!isNaN(numValue)) {
            // Emit the value changed signal
            valueEdited(numValue);
        }
    }
    
    // Final validation when editing is finished
    onEditingFinished: {
        if (text === "" || text === "-" || text === ".") {
            text = "";
            valueEdited(null);
            return;
        }
        
        var numValue = parseFloat(text);
        
        // Check if the value is a valid number
        if (isNaN(numValue)) {
            text = "";
            valueEdited(null);
        } else {
            // Format the number with correct decimal places
            if (decimalPlaces > 0) {
                text = numValue.toFixed(decimalPlaces);
            } else {
                text = Math.round(numValue).toString();
            }
            valueEdited(decimalPlaces > 0 ? numValue : Math.round(numValue));
        }
    }

    // Style based on state
    background: Rectangle {
        anchors.fill: parent
        color: {
            if (!internalNumberField.enabled)
                return Style.fieldBackgroundColorDisabled;
            else if (internalNumberField.pressed)
                return Style.fieldBackgroundPressedColor;
            else
                return Style.fieldBackgroundColor;
        }
        radius: Style.borderRadius

        border {
            width: Style.borderWidth
            color: {
                if (internalNumberField.hasError)
                    return Style.borderColorError;
                else if (!internalNumberField.enabled)
                    return Style.borderColorDisabled;
                else if (internalNumberField.activeFocus)
                    return Style.borderColorFocus;
                else if (internalNumberField.hovered)
                    return Style.highlightColor;
                else
                    return Style.borderColor;
            }
        }
    }
}
