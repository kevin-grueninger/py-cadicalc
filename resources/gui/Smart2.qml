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
            text: "SMART-2 Score: "
        }

        Button {
            text: translate.tr("k_calculate")
            onClicked: {
                smart2Bridge.calculateScore();
            }
        }
    }
}