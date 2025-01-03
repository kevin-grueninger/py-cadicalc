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
            text: translate.tr("k_create_patient")
            font.pixelSize: 20
        }

        Column {
            Text {
                text: translate.tr("k_patient_info")
                font.pixelSize: 16
            }

            GridLayout {
                id: patient_grid

                columnSpacing: 30
                rowSpacing: 10
                columns: 2

                Repeater {
                    model: createPatientBridge.get_patient_fields()

                    delegate: RowLayout {
                        
                        Text {
                            width: 300
                            parent: patient_grid
                            text: modelData
                        }

                        TextField {
                            width: 300
                            parent: patient_grid
                            placeholderText: translate.tr("k_enter")+ ": " + modelData
                        }

                    }

                }

            }

        }

        Column {
            Text {
                text: translate.tr("k_medical_info")
                font.pixelSize: 16
            }

            GridLayout {
                id: data_grid

                anchors.fill: parent
                columns: 2

                Repeater {
                    model: createPatientBridge.get_medical_fields()

                    RowLayout {
                        TextField {
                            
                            

                            Layout.fillWidth: true
                            Layout.fillHeight: true
                            width: 300
                            parent: data_grid
                            placeholderText: translate.tr("k_enter") + ": "+ modelData
                        }

                        Label {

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
