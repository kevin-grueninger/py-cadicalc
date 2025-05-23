import Gui 1.0
// textField.qml - A styled text field component
import QtQuick 2.15
import QtQuick.Controls 2.15

TextField {
    id: internalTextField

    property bool hasError: false
    // Input validation (optional)
    property var validator: null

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

    // Style based on state
    background: Rectangle {
        anchors.fill: parent
        color: {
            if (!internalTextField.enabled)
                return Style.fieldBackgroundColorDisabled;
            else if (internalTextField.pressed)
                return Style.fieldBackgroundPressedColor;
            else
                return Style.fieldBackgroundColor;
        }
        radius: Style.borderRadius

        border {
            width: Style.borderWidth
            color: {
                if (internalTextField.hasError)
                    return Style.borderColorError;
                else if (!internalTextField.enabled)
                    return Style.borderColorDisabled;
                else if (internalTextField.activeFocus)
                    return Style.borderColorFocus;
                else if (internalTextField.hovered)
                    return Style.highlightColor;
                else
                    return Style.borderColor;
            }
        }

    }

}
