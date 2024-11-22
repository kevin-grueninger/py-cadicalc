// The table view containing the patients test data

import QtQuick 2.15
import QtQuick.Controls 2.15
import QtQuick.Layouts 1.15

Rectangle {
    id: table

    width: parent.width
    height: parent.height

    ScrollView {
        anchors.fill: parent

        Column {
            width: parent.width

            Repeater {
                id: patientRepeater
                model: patientDataModel

                delegate: Rectangle {
                    width: parent.width
                    height: 50

                    TableRow {
                        id: tableRow
                        width: parent.width
                        height: parent.height
                        name: model.name
                        value: model.value
                        dataType: model.type
                    }
                    
                    Component.onCompleted: {
                        console.log("Table row: " + model.name + " " + model.value)
                    }
                    
                }
            }
        }
    }
}
