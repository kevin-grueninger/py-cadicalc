// The table view containing the patients test data

import QtQuick 2.15
import QtQuick.Controls 2.15
import QtQuick.Layouts 2.15

Rectangle {
    id: table

    width: parent.width
    height: parent.height
    anchors.horizontalCenter: parent.horizontalCenter



    ScrollView {
        id: scrollView

        anchors.fill: parent
        anchors.horizontalCenter: parent.horizontalCenter
        clip: true
        ScrollBar.vertical.policy: ScrollBar.AsNeeded
        ScrollBar.horizontal.policy: ScrollBar.AsNeeded

        ColumnLayout {
            width: scrollView.width
            spacing: 10

            Text {
                Layout.alignment: Qt.AlignHCenter
                text: translate.phrase("k_p_patient_data_view")
                font.bold: true
                font.pointSize: 16
            }

            Rectangle {
                width: parent.width
                height: 30
                color: "transparent"
            }

            GridLayout {
                Layout.fillWidth: true
                columns: 2

                Repeater {
                    model: patientDataModel

                    Text {
                        // font.pointSize: 14

                        id: nameText

                        Layout.column: 0
                        Layout.row: model.index
                        Layout.preferredWidth: table.width * 0.4
                        text: model.name
                        font.bold: true
                    }

                }

                Repeater {
                    model: patientDataModel

                    TableRow {
                        id: tableRow

                        Layout.column: 1
                        Layout.row: model.index
                        Layout.preferredWidth: table.width * 0.6
                        name: model.name
                        value: model.value
                    }

                }

            }

            // Spacer at the bottom
            Item {
                Layout.fillWidth: true
                Layout.preferredHeight: 200
            }

        }

    }

}
