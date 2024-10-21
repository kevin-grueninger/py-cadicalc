// Component for displaying general patient information

import QtQuick 2.15
import QtQuick.Controls 2.15
import QtQuick.Layouts 1.15

Rectangle {
    id: patientInfo


    Component {
        id: patientInfoComponent

        Column {
            id: patientInfoColumn

            spacing: 10

            Text {
                id: patientName

                text: patient ? "Name: " + patient.name : "Unknown"
                font.bold: true
            }

            Text {
                id: patientAge

                text: patient ? "Age: " + patient.age : "Unknown"
            }

            Text {
                id: patientGender

                text: patient ? "Gender: " + patient.gender : "Unknown"
            }

            Text {
                id: patientDob

                text: patient ? "Date of Birth: " + patient.dob : "Unknown"
            }

            Text {
                id: patientWeight

                text: patient ? "Weight: " + patient.weight : "Unknown"
            }

            RowLayout {
                width: parent.width
                spacing: 10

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

    Loader {
        id: patientLoader

        sourceComponent: patientInfoComponent
        onLoaded: {
            if (patient) {
                patientName.text = "Name: " + patient.name;
                patientAge.text = "Age: " + patient.age;
                patientGender.text = "Gender: " + patient.gender;
                patientDob.text = "Date of Birth: " + patient.dob;
                patientWeight.text = "Weight: " + patient.weight;
            } else {
                patientName.text = "Name: Unknown";
                patientAge.text = "Age: Unknown";
                patientGender.text = "Gender: Unknown";
                patientDob.text = "Date of Birth: Unknown";
                patientWeight.text = "Weight: Unknown";
            }
        }
    }

}
