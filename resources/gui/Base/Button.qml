// Button.qml - A styled button component
import QtQuick 2.15
import QtQuick.Controls 2.15
import ".." as Gui
import "../"

Button {
    id: baseButton
    
    // Use style properties
    height: Style.button.height
    implicitWidth: Math.max(Style.button.minWidth, contentItem.implicitWidth + 2 * Style.button.padding)
    
    // Set default font
    font {
        family: Style.fontFamily
        pixelSize: Style.fontSizeDefault
        weight: Style.button.fontWeight
    }
    
    // Visual states
    property bool isAccent: false  // Set to true to use accent color styling
    
    // Style component reference based on isAccent
    property QtObject styleRef: isAccent ? Style.primaryButton : Style.button
    
    // Background
    background: Rectangle {
        anchors.fill: parent
        color: {
            if (!baseButton.enabled) {
                return styleRef.backgroundColorDisabled;
            } else if (baseButton.pressed) {
                return styleRef.backgroundColorPressed;
            } else if (baseButton.hovered) {
                return styleRef.backgroundColorHover;
            } else {
                return styleRef.backgroundColor;
            }
        }
        
        border {
            width: styleRef.borderWidth
            color: {
                if (!baseButton.enabled) {
                    return styleRef.borderColorDisabled;
                } else if (baseButton.pressed) {
                    return styleRef.borderColorPressed || styleRef.borderColor;
                } else if (baseButton.hovered) {
                    return styleRef.borderColorHover || styleRef.borderColor;
                } else {
                    return styleRef.borderColor;
                }
            }
        }
        
        radius: styleRef.borderRadius
        
        // Ripple effect
        Rectangle {
            id: ripple
            anchors.fill: parent
            color: styleRef.rippleColor
            radius: parent.radius
            opacity: 0
            
            SequentialAnimation {
                id: rippleAnim
                NumberAnimation { target: ripple; property: "opacity"; to: 0.3; duration: 100 }
                NumberAnimation { target: ripple; property: "opacity"; to: 0.0; duration: 300 }
            }
        }
    }
    
    // Text
    contentItem: Text {
        text: baseButton.text
        font: baseButton.font
        horizontalAlignment: Text.AlignHCenter
        verticalAlignment: Text.AlignVCenter
        color: baseButton.enabled ? styleRef.textColor : styleRef.textColorDisabled
        elide: Text.ElideRight
        rightPadding: Style.defaultPadding
        leftPadding: Style.defaultPadding
    }
    
    // Mouse handling for ripple effect
    onPressed: {
        rippleAnim.restart()
    }
}
