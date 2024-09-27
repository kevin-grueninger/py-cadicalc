// A single data row in the table view

import QtQuick 2.15
import QtQuick.Controls 2.15
import QtQuick.Layouts 2.15

Rectangle {
    id: tableRow

    property string name: ""
    property string value: ""

    width: parent.width
    height: 50

    RowLayout {
        // Rectangle {
        //     border.color: "#000000"
        //     border.width: 1
        //     border.color: "#000000"
        //     border.width: 1
        //     Text {
        //         text: value
        //         anchors.left: parent.left
        //         anchors.leftMargin: 10
        //         anchors.verticalCenter: parent.verticalCenter
        //     }
        // }
        //     Text {
        //         text: name
        //         anchors.left: parent.left
        //         anchors.leftMargin: 10
        //         anchors.verticalCenter: parent.verticalCenter
        //     }
        // }
        // Rectangle {

        anchors.fill: parent

        TableCell {
            text: name
        }

        TableCell {
            text: value
        }

    }

}
