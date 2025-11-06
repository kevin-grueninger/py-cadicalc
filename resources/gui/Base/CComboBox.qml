import "../Style"
import Gui 1.0
import QtQuick 2.15
import QtQuick.Controls 2.15

ComboBox {
    id: baseComboBox

    property string placeholderText: ""
    property color borderColorOverride: "transparent"  // Default to transparent instead of undefined

    implicitWidth: 180
    implicitHeight: Style.comboBox.height

    contentItem: Text {
        leftPadding: Style.defaultPadding
        rightPadding: Style.defaultPadding + indicator.width
        text: baseComboBox.displayText && baseComboBox.displayText.length > 0 ? baseComboBox.displayText : baseComboBox.placeholderText
        font.family: Style.fontFamily
        font.pixelSize: Style.fontSizeDefault
        color: baseComboBox.enabled ? Style.comboBox.textColor : Style.comboBox.textColorDisabled
        verticalAlignment: Text.AlignVCenter
        elide: Text.ElideRight
    }

    background: Rectangle {
        radius: Style.comboBox.borderRadius
        border.width: Style.comboBox.borderWidth
        border.color: baseComboBox.borderColorOverride !== "transparent"
            ? baseComboBox.borderColorOverride
            : baseComboBox.enabled
                ? (baseComboBox.activeFocus ? Style.comboBox.borderColorFocus : Style.comboBox.borderColor)
                : Style.comboBox.borderColorDisabled
        color: baseComboBox.enabled
            ? (baseComboBox.pressed ? Style.comboBox.backgroundColorPressed : Style.comboBox.backgroundColor)
            : Style.comboBox.backgroundColorDisabled
    }

    indicator: Canvas {
        id: indicator
        width: 12
        height: 8
        anchors.right: parent.right
        anchors.rightMargin: Style.smallPadding
        anchors.verticalCenter: parent.verticalCenter
        contextType: "2d"

        onPaint: {
            context.reset()
            context.beginPath()
            context.moveTo(0, 0)
            context.lineTo(width, 0)
            context.lineTo(width / 2, height)
            context.closePath()
            context.fillStyle = baseComboBox.enabled ? Style.comboBox.arrowColor : Style.comboBox.arrowColorDisabled
            context.fill()
        }

        Connections {
            target: baseComboBox
            function onEnabledChanged() { indicator.requestPaint() }
            function onPressedChanged() { indicator.requestPaint() }
        }
    }
}
