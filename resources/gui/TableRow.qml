// A single data row in the table view

import QtQuick 2.15
import QtQuick.Controls 2.15
import QtQuick.Layouts 2.15

Rectangle {
    id: tableRow

    property string name: ""
    property string value: ""

    width: 800
    height: 50
    anchors.fill: parent

    RowLayout {
        anchors.fill: parent

        Rectangle {
            border.color: "black"
            border.width: 10

            Text {
                text: name
                anchors.left: parent.left
                anchors.leftMargin: 10
                anchors.verticalCenter: parent.verticalCenter
            }

        }

        Rectangle {
            border.color: "black"
            border.width: 10

            Text {
                text: value
                anchors.left: name.right
                anchors.leftMargin: 10
                anchors.verticalCenter: parent.verticalCenter
            }

        }

    }

}
