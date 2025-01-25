// The table view containing the patients test data

import QtQuick 2.15
import QtQuick.Controls 2.15
import QtQuick.Layouts 1.15

Rectangle {
    id: table

    width: parent.width
    height: parent.height
    anchors.horizontalCenter: parent.horizontalCenter

    ColumnLayout {
        id: title

        anchors.top: parent.top
        anchors.horizontalCenter: parent.horizontalCenter
        height: 50

        Text {
            text: translate.phrase("k_p_patient_data_view")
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
        anchors.horizontalCenter: parent.horizontalCenter

        Column {
            width: parent.width
            height: parent.height
            
            
        anchors.horizontalCenter: parent.horizontalCenter
            
            

            Repeater {
                id: patientRepeater

                model: patientDataModel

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
