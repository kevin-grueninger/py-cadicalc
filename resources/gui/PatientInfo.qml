// Component for displaying general patient information

import QtQuick 2.15
import QtQuick.Controls 2.15
import QtQuick.Layouts 1.15

Rectangle {
    id: patientInfo

    property var patient: patientDataModel
    property alias loaderItem: patientLoader.item

    function loadPatientData() {
        if (patient.is_loaded) {
            patientLoader.sourceComponent = patientInfoComponent;
            patientLoader.item.name =   "Name" + ": " + patient.name;
            patientLoader.item.age =    "Age" + ": " + patient.get_field("age");
            patientLoader.item.gender = "Sex" + ": " + patient.get_field("sex");
            patientLoader.item.dob =    "Date of Birth: " + patient.dob;
            patientLoader.item.weight = "Weight: " + patient.get_field("weight");
        } else {
            patientLoader.sourceComponent = emptyPatientComponent;
        }
    }

    Component.onCompleted: {
        if (patient.is_loaded)
            loadPatientData();

    }
    onVisibleChanged: {
        if (visible && patient.is_loaded)
            loadPatientData();

    }

    Loader {
        id: patientLoader

        sourceComponent: emptyPatientComponent
    }

    Connections {
        function onPatientLoaded() {
            loadPatientData();
        }

        target: patient
    }

    Component {
        id: patientInfoComponent

        Column {
            id: patientInfoColumn

            property alias info_visibility: patientInfoColumn.visible
            property alias name: patientName.text
            property alias age: patientAge.text
            property alias gender: patientGender.text
            property alias dob: patientDob.text
            property alias weight: patientWeight.text

            spacing: 10

            Text {
                id: patientName

                text: translate.tr("Name") + ": "
                font.bold: true
            }

            Text {
                id: patientAge

                text: translate.tr("Age") + ": "
            }

            Text {
                id: patientGender

                text: translate.tr("Gender") + ": "
            }

            Text {
                id: patientDob

                text: translate.tr("Date of Birth") + ": "
            }

            Text {
                id: patientWeight

                text: translate.tr("Weight") + ": "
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

    Component {
        id: emptyPatientComponent

        Rectangle {
            id: emptyPatientInfo

            width: parent.width
            height: parent.height
            anchors.centerIn: parent
            color: "red"

            Text {
                text: "No patient data loaded"
            }

        }

    }

}
