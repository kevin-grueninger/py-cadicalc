import QtQuick 2.0
import QtQuick.Controls 2.15

Rectangle {
    width: 400
    height: 300

    Column {
        spacing: 10
        anchors.centerIn: parent

        TText {
            id: scoreLabel

            key: "k_smart2_score"
        }

        Button {
            onClicked: {
                smart2Bridge.calculateScore();
            }

            TText {
                key: "k_calculate"
                anchors.centerIn: parent
            }

        }

    }

}
