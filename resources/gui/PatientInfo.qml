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
            patientLoader.item.name = translate.tr("k_name") + ": " + patient.name;
            patientLoader.item.age = translate.tr("k_age") + ": " + patient.get_field("age");
            patientLoader.item.gender = translate.tr("k_sex") + ": " + patient.get_field("sex");
            patientLoader.item.dob = translate.tr("k_dob") + ": " + patient.dob;
            patientLoader.item.weight = translate.tr("k_weight") + ": " + patient.get_field("weight");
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

                text: translate.tr("k_name") + ": "
                font.bold: true
            }

            Text {
                id: patientAge

                text: translate.tr("k_age") + ": "
            }

            Text {
                id: patientGender

                text: translate.tr("k_gender") + ": "
            }

            Text {
                id: patientDob

                text: translate.tr("k_dob") + ": "
            }

            Text {
                id: patientWeight

                text: translate.tr("k_weight") + ": "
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
                text: translate.tr("k_no_patient")
            }

        }

    }

}
