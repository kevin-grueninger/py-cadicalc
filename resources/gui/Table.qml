// Generic table using the table model

import QtQuick 2.15
import QtQuick.Controls 2.15
import QtQuick.Layouts 1.15

Rectangle {
    id: table

    property var title: null

    width: parent.width
    height: parent.height

    ColumnLayout {
        id: title

        anchors.top: parent.top
        anchors.horizontalCenter: parent.horizontalCenter
        height: table.title ? 50 : 0

        Text {
            text: table.title
            font.bold: true
            font.pointSize: 16
        }

        Rectangle {
            width: parent.width
            height: 30
            color: "transparent"
        }

    }

    ScrollView {
        // anchors.fill: parent
        anchors.top: title.bottom
        height: parent.height
        width: parent.width

        Column {
            width: parent.width
            height: parent.height

            Repeater {
                id: tableRepeater

                model: tableModel

                delegate: Rectangle {
                    width: parent.width
                    height: tableRow.height

                    TableRow {
                        id: tableRow

                        width: table.width
                        height: parent.height
                        name: model.name
                        value: model.value
                        type: model.type
                        editable: false
                    }

                }

            }

            // Add a Spacer element to create extra space at the bottom
            Rectangle {
                width: parent.width
                height: 200 // Adjust the height as needed
                color: "transparent"
            }

        }

    }

}
