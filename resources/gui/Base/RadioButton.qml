// RadioButton.qml - A styled radio button component
import QtQuick 2.15
import QtQuick.Controls 2.15
import ".." as Gui
import "../Style"

RadioButton {
    id: baseRadioButton
    
    // Size properties
    implicitWidth: indicator.width + spacing + contentItem.implicitWidth
    implicitHeight: Math.max(Style.radioButton.size, contentItem.implicitHeight)
    spacing: Style.radioButton.labelSpacing
    
    // Text style
    font {
        family: Style.fontFamily
        pixelSize: Style.fontSizeDefault
    }
    
    // Custom indicator
    indicator: Rectangle {
        implicitWidth: Style.radioButton.size
        implicitHeight: Style.radioButton.size
        x: 0
        y: parent.height / 2 - height / 2
        radius: width / 2
        
        color: {
            if (!baseRadioButton.enabled) {
                return Style.radioButton.backgroundColorDisabled
            } else {
                return Style.radioButton.backgroundColor
            }
        }
        
        border {
            width: Style.radioButton.borderWidth
            color: {
                if (!baseRadioButton.enabled) {
                    return Style.radioButton.borderColorDisabled
                } else if (baseRadioButton.activeFocus) {
                    return Style.radioButton.borderColorFocus
                } else if (baseRadioButton.hovered) {
                    return Style.radioButton.borderColorHover
                } else {
                    return Style.radioButton.borderColor
                }
            }
        }
        
        // Dot indicator
        Rectangle {
            width: parent.width * 0.6
            height: width
            radius: width / 2
            color: baseRadioButton.enabled ? Style.radioButton.dotColor : Style.radioButton.dotColorDisabled
            anchors.centerIn: parent
            visible: baseRadioButton.checked
            
            // Scale animation when checked
            scale: baseRadioButton.checked ? 1.0 : 0.0
            Behavior on scale {
                NumberAnimation { duration: 100 }
            }
        }
    }
    
    // Text label
    contentItem: Text {
        text: baseRadioButton.text
        font: baseRadioButton.font
        opacity: enabled ? 1.0 : 0.3
        color: baseRadioButton.enabled ? Style.radioButton.labelColor : Style.radioButton.labelColorDisabled
        verticalAlignment: Text.AlignVCenter
        leftPadding: baseRadioButton.indicator.width + baseRadioButton.spacing
        wrapMode: Text.Wrap
    }
    
    // Ripple effect for better UX
    background: Rectangle {
        id: ripple
        implicitWidth: 40
        implicitHeight: 40
        x: parent.width / 2 - width / 2
        y: parent.height / 2 - height / 2
        color: Style.radioButton.rippleColor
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
            if (baseRadioButton.enabled) {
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
