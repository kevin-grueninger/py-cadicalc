import QtQuick 2.0
import QtQuick.Controls 2.15

Rectangle {
    width: 400
    height: 300

    Column {
        spacing: 10
        anchors.centerIn: parent

        Text {
            id: scoreLabel
            text: "CHA₂DS₂-VASc Score: "
        }

        Button {
            text: "Calculate"
            onClicked: {
                chadsVascBridge.calculateScore();
            }
        }
    }
}