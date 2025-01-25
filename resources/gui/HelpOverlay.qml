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
        color: "lightyellow"
        border.color: "black"
        radius: 5
        opacity: 0.9

        Label {
            id: helpLabel
            anchors.centerIn: parent
            wrapMode: Text.Wrap
            text: ""
            padding: 10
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
    }
}
