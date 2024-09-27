// The table view containing the patients test data

import QtQuick 2.15
import QtQuick.Controls 2.15
import QtQuick.Layouts 1.15

Rectangle {
    id: table

    // anchors.fill: parent
    width: parent.width
    height: parent.height

    ScrollView {
        anchors.fill: parent

        Column {
            width: parent.width

            Repeater {
                model: patientDataModel

                delegate: Rectangle {
                    width: parent.width
                    height: 50
                    // color: "lightgray"
                    // border.color: "black"
                    // border.width: 1

                    TableRow {
                        id: tableRow

                        width: parent.width
                        height: parent.height
                        name: model.name
                        value: model.value
                    }

                }

            }

        }

    }

}
