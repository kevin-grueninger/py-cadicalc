// Component for displaying general patient information

import QtQuick 2.15
import QtQuick.Controls 2.15
import QtQuick.Layouts 1.15

Rectangle {
    id: patientInfo

    property var patient: patientDataModel

    Loader {
        id: patientLoader

        sourceComponent: patientInfoComponent
    }

    Connections {
        function onPatientLoaded() {
            console.log(patient.is_loaded);
            if (patient) {
                if (patient.is_loaded) {
                    patientLoader.item.visible = true;
                    patientLoader.item.text = "Name: " + patient.name();
                    patientLoader.item.text = "Age: " + patient.patient_props.age();
                    patientLoader.item.text = "Gender: " + patient.patient_props.gender();
                    patientLoader.item.text = "Date of Birth: " + patient.patient_props.dob();
                    patientLoader.item.text = "Weight: " + patient.patient_props.weight();
                } else {
                    patientInfoColumn.visible = false;
                    patientName.text = "Name: Unknown";
                    patientAge.text = "Age: Unknown";
                    patientGender.text = "Gender: Unknown";
                    patientDob.text = "Date of Birth: Unknown";
                    patientWeight.text = "Weight: Unknown";
                }
            }
        }

        target: patient
    }

    Component {
        id: patientInfoComponent

        Item {
            id: patientInfoItem

            Rectangle {
                id: noPatientInfo

                anchors.fill: parent
                visible: false
                anchors.centerIn: parent

                Text {
                    text: "No patient information available"
                }

            }

            Column {
                id: patientInfoColumn

                visible: false
                spacing: 10

                Text {
                    id: patientName

                    text: "Name: "
                    font.bold: true
                }

                Text {
                    id: patientAge

                    text: "Age: "
                }

                Text {
                    id: patientGender

                    text: "Gender: "
                }

                Text {
                    id: patientDob

                    text: "Date of Birth: "
                }

                Text {
                    id: patientWeight

                    text: "Weight: "
                }

                RowLayout {
                    width: parent.width
                    spacing: 10
                    Layout.fillWidth: true
                    Layout.fillHeight: true

                    Button {
                        text: "Calculate CHA₂DS₂-VASc"
                        Layout.fillWidth: true
                    }

                    Button {
                        text: "Calculate BCN-BIO"
                        Layout.fillWidth: true
                    }

                    Button {
                        text: "Calculate SMART"
                        Layout.fillWidth: true
                    }

                    Button {
                        text: "Calculate SMART-2"
                        Layout.fillWidth: true
                    }

                }

            }

        }

    }

}
