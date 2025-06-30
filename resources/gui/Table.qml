pragma ComponentBehavior: Bound
// Generic table using the table model

import QtQuick 2.15
import QtQuick.Controls 2.15
import QtQuick.Layouts 2.15

Rectangle {
    id: table

    property var title: translate.tr("k_title")

    width: parent.width
    height: parent.height

    ColumnLayout {
        id: title

        anchors.top: parent.top
        anchors.horizontalCenter: parent.horizontalCenter
        height: table.title ? 50 : 0

        Text {
            Layout.fillWidth: true
            text: table.title
            font.bold: true
            font.pointSize: 16
        }

        Rectangle {
            Layout.fillWidth: true
            color: "transparent"
        }

    }

    ScrollView {
        anchors.fill: parent
        anchors.top: title.bottom

        Column {
            anchors.fill: parent

            Repeater {
                id: tableRepeater
                anchors.fill: parent

                model: tableModel

                delegate: Rectangle {
                    required property var model
                    required property int index

                    height: tableRow.height

                    TableRow {
                        id: tableRow

                        width: table.width
                        height: parent.height
                        name: parent.model ? parent.model.name || "" : ""
                        value: parent.model ? parent.model.value || "" : ""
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

    Component.onCompleted: {
        // Load the clinical data resource if not already loaded
        if (!tableModel.hasData()) {
            tableModel.load_resource("data/clinical_data");
        }
        console.log("TableModel has data:", tableModel.hasData());
        console.log("TableModel row count:", tableModel.rowCount());
    }

}
