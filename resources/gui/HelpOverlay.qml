import QtQuick 2.15
import QtQuick.Controls 2.15

Item {
    id: helpOverlay
    visible: false
    z: 1000 // Ensure it floats above other elements

    property alias helpText: helpLabel.text

    Rectangle {
        id: helpBackground
        anchors.fill: parent
        color: Style.tooltip.backgroundColor
        border.color: Style.borderColor
        radius: Style.tooltip.borderRadius
        opacity: 0.95

        Label {
            id: helpLabel
            anchors.centerIn: parent
            width: parent.width - Style.defaultPadding * 2
            wrapMode: Text.Wrap
            text: ""
            padding: Style.smallPadding
            
            font.family: Style.fontFamily
            font.pixelSize: Style.tooltip.fontSize
            color: Style.tooltip.textColor
        }
    }

    MouseArea {
        id: mouseArea
        anchors.fill: parent
        hoverEnabled: true
        onEntered: helpOverlay.visible = true
        onExited: helpOverlay.visible = false
    }

    function get(key) {
        // Replace this with actual help text retrieval logic
        helpOverlay.helpText = "Help message for " + key
        helpOverlay.visible = true
    }
}
