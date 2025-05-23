// CheckBox.qml - A styled checkbox component
import QtQuick 2.15
import QtQuick.Controls 2.15
import ".." as Gui
import "../Style"


CheckBox {
    id: baseCheckbox
    
    // Size properties
    implicitWidth: indicator.width + spacing + contentItem.implicitWidth
    implicitHeight: Math.max(Style.checkbox.size, contentItem.implicitHeight)
    spacing: Style.checkbox.labelSpacing
    
    // Text style
    font {
        family: Style.fontFamily
        pixelSize: Style.fontSizeDefault
    }
    
    // Custom indicator
    indicator: Rectangle {
        implicitWidth: Style.checkbox.size
        implicitHeight: Style.checkbox.size
        x: 0
        y: parent.height / 2 - height / 2
        
        color: {
            if (!baseCheckbox.enabled) {
                return baseCheckbox.checked ? Style.checkbox.backgroundColorCheckedDisabled : Style.checkbox.backgroundColorDisabled
            } else {
                return baseCheckbox.checked ? Style.checkbox.backgroundColorChecked : Style.checkbox.backgroundColor
            }
        }
        
        border {
            width: Style.checkbox.borderWidth
            color: {
                if (!baseCheckbox.enabled) {
                    return Style.checkbox.borderColorDisabled
                } else if (baseCheckbox.activeFocus) {
                    return Style.checkbox.borderColorFocus
                } else if (baseCheckbox.hovered) {
                    return Style.checkbox.borderColorHover
                } else {
                    return Style.checkbox.borderColor
                }
            }
        }
        
        radius: Style.checkbox.borderRadius
        
        // Checkmark
        Rectangle {
            id: checkmark
            anchors.centerIn: parent
            width: parent.width - 6
            height: 2
            color: Style.checkbox.checkmarkColor
            rotation: 45
            antialiasing: true
            visible: baseCheckbox.checked
            
            Rectangle {
                anchors.centerIn: parent
                width: 2
                height: parent.width
                color: parent.color
                antialiasing: true
            }
        }
    }
    
    // Text label
    contentItem: Text {
        text: baseCheckbox.text
        font: baseCheckbox.font
        opacity: enabled ? 1.0 : 0.3
        color: baseCheckbox.enabled ? Style.checkbox.labelColor : Style.checkbox.labelColorDisabled
        verticalAlignment: Text.AlignVCenter
        leftPadding: baseCheckbox.indicator.width + baseCheckbox.spacing
        wrapMode: Text.Wrap
    }
    
    // Ripple effect for better UX
    background: Rectangle {
        id: ripple
        implicitWidth: 40
        implicitHeight: 40
        x: parent.width / 2 - width / 2
        y: parent.height / 2 - height / 2
        color: Style.checkbox.rippleColor
        scale: 0.5
        radius: width / 2
        opacity: 0
        
        Behavior on opacity {
            NumberAnimation { duration: 200 }
        }
        
        Behavior on scale {
            NumberAnimation { duration: 200 }
        }
    }
    
    // Handle mouse interactions for ripple effect
    MouseArea {
        anchors.fill: parent
        acceptedButtons: Qt.NoButton
        hoverEnabled: true
        
        onEntered: {
            if (baseCheckbox.enabled) {
                ripple.opacity = 0.1
                ripple.scale = 1.0
            }
        }
        
        onExited: {
            ripple.opacity = 0
            ripple.scale = 0.5
        }
    }
    
    onPressedChanged: {
        if (pressed) {
            ripple.opacity = 0.2
            ripple.scale = 0.8
        } else {
            ripple.opacity = 0
            ripple.scale = 0.5
        }
    }
}
