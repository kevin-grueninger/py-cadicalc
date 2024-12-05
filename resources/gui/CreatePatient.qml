// Dialog for creating a new patient

import QtQuick 2.15
import QtQuick.Controls 2.15
import QtQuick.Layouts 1.15

ScrollView {
    id: createPatientDialog

    anchors.fill: parent
    Layout.fillWidth: true

    ColumnLayout {
        id: patientFields

        anchors.centerIn: parent

        Text {
            text: translate.tr("Create a new patient")
            font.pixelSize: 20
        }

        Column {
            Text {
                text: "Patient Information"
                font.pixelSize: 16
            }

            GridLayout {
                id: patient_grid

                columnSpacing: 30
                rowSpacing: 10
                columns: 2

                Repeater {
                    model: createPatientBridge.get_patient_fields()

                    delegate: Item {
                        width: parent.width / 2

                        Label {
                            width: 300
                            parent: patient_grid
                            text: modelData
                            Layout.alignment: Qt.AlignLeft
                        }

                        TextField {
                            width: 300
                            parent: patient_grid
                            Layout.alignment: Qt.AlignRight
                            placeholderText: "Enter " + modelData
                        }

                    }

                }

            }

        }

        Column {
            Text {
                text: "Medical Information"
                font.pixelSize: 16
            }

            GridLayout {
                id: data_grid

                anchors.fill: parent
                columns: 2

                Repeater {
                    model: createPatientBridge.get_medical_fields()

                    Item {
                        TextField {
                            Layout.row: index
                            Layout.column: 1
                            Layout.fillWidth: true
                            Layout.fillHeight: true
                            width: 300
                            parent: data_grid
                            placeholderText: "Enter " + modelData
                        }

                        Label {
                            Layout.row: index
                            Layout.column: 0
                            Layout.fillWidth: true
                            Layout.fillHeight: true
                            width: 300
                            parent: data_grid
                            text: modelData
                        }

                    }

                }

            }

        }

        Rectangle {
            width: parent.width
            height: 100
            color: "transparent"
        }

    }

}
