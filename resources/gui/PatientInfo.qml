// Component for displaying general patient information

import QtQuick 2.15
import QtQuick.Controls 2.15
import QtQuick.Layouts 2.15

Rectangle {
    id: patientInfo

    property var patient: patientDataModel
    property alias loaderItem: patientLoader.item
    property var score: patient.score

    function loadPatientData() {
        if (patient.is_loaded) {
            patientLoader.sourceComponent = patientInfoComponent;
            patientLoader.item.name = patient.name;
            patientLoader.item.age = String(patient.get_field("age"));
            patientLoader.item.gender = patient.get_field("sex");
            patientLoader.item.dob = patient.dob;
            patientLoader.item.weight = patient.get_field("weight") + " kg";
        } else {
            patientLoader.sourceComponent = emptyPatientComponent;
        }
    }

    Layout.fillWidth: true
    Layout.fillHeight: true
    Component.onCompleted: {
        if (patient.is_loaded)
            loadPatientData();

    }
    onVisibleChanged: {
        if (visible && patient.is_loaded)
            loadPatientData();

    }

    ScrollView {
        clip: true
        ScrollBar.vertical.policy: ScrollBar.AsNeeded
        ScrollBar.horizontal.policy: ScrollBar.AsNeeded
        width: parent.width

        Loader {
            id: patientLoader

            sourceComponent: emptyPatientComponent
        }

    }

    Connections {
        function onPatientLoaded() {
            loadPatientData();
        }

        target: patient
    }

    Component {
        // Displays patient info when a patient is loaded
        id: patientInfoComponent

        Column {
            //     id: patientName
            //     text: translate.tr("k_name") + ": "
            //     font.bold: true
            // }
            // Text {
            //     id: patientAge
            //     text: translate.tr("k_age") + ": "
            // }
            // Text {
            //     id: patientGender
            //     text: translate.tr("k_gender") + ": "
            // }
            // Text {
            //     id: patientDob
            //     text: translate.tr("k_dob") + ": "
            // }
            // Text {
            //     id: patientWeight
            //     text: translate.tr("k_weight") + ": "
            // }

            id: patientInfoColumn

            property alias info_visibility: patientInfoColumn.visible
            property alias name: patientName.text
            property alias age: patientAge.text
            property alias gender: patientGender.text
            property alias dob: patientDob.text
            property alias weight: patientWeight.text

            objectName: "patientInfoColumn"
            width: patientInfo.width
            height: 300
            spacing: 10

            GridLayout {
                columns: 2
                width: parent.width / 3

                Text {
                    id: patientNameLabel

                    text: translate.tr("k_name") + ": "
                    font.bold: true
                }

                Text {
                    id: patientName

                    text: ""
                }

                Text {
                    id: patientAgeLabel

                    text: translate.tr("k_age") + ": "
                    font.bold: true
                }

                Text {
                    id: patientAge

                    text: ""
                }

                Text {
                    id: patientGenderLabel

                    text: translate.tr("k_gender") + ": "
                    font.bold: true
                }

                Text {
                    id: patientGender

                    text: ""
                }

                Text {
                    id: patientDobLabel

                    text: translate.tr("k_dob") + ": "
                    font.bold: true
                }

                Text {
                    id: patientDob

                    text: ""
                }

                Text {
                    id: patientWeightLabel

                    text: translate.tr("k_weight") + ": "
                    font.bold: true
                }

                Text {
                    id: patientWeight

                    text: ""
                }

            }
            // Text {

            GridLayout {
                id: scoreButtons

                Layout.fillWidth: true
                Layout.fillHeight: true
                anchors.left: parent.left
                anchors.right: parent.right
                columns: (parent.width > 400) ? 4 : 1

                Button {
                    text: translate.phrase("k_button_calc_chadsvasc")
                    Layout.fillWidth: true
                    onClicked: {
                        var scoreBridge = patient.calculate_chadsvasc();
                        patientInfo.score = scoreBridge;
                    }
                }

                BcnBio {
                }

                Button {
                    text: translate.phrase("k_button_calc_smart")
                    Layout.fillWidth: true
                    onClicked: {
                        var scoreBridge = patient.calculate_smart();
                        patientInfo.score = scoreBridge;
                    }
                }

                Button {
                    text: translate.phrase("k_button_calc_smart2")
                    Layout.fillWidth: true
                }

            }

            ColumnLayout {
                id: scoreLayout

                Layout.fillWidth: true
                Layout.fillHeight: true
                anchors.horizontalCenter: parent.horizontalCenter
                visible: patientInfo.score != undefined

                RowLayout {
                    Text {
                        text: translate.tr("k_score") + ": "
                        font.bold: true
                    }

                    Text {
                        id: score

                        text: patientInfo.score ? String(patientInfo.score.score) : ""
                    }

                }

                RowLayout {
                    Text {
                        text: translate.tr("k_grade") + ": "
                        font.bold: true
                    }

                    Text {
                        id: grade

                        text: patientInfo.score ? String(patientInfo.score.grade) : ""
                    }

                }

                Loader {
                    id: graphLoader

                    width: parent.width
                    height: implicitHeight
                    sourceComponent: graphSelector
                }

            }

            RowLayout {
                Layout.fillWidth: true
                Layout.fillHeight: true
                anchors.horizontalCenter: parent.horizontalCenter
                visible: patientInfo.score != undefined

                Button {
                    text: translate.phrase("k_p_clear_score")
                    Layout.fillWidth: true
                    onClicked: {
                        patient.clear_score();
                    }
                }

            }

        }

    }

    Component {
        id: emptyPatientComponent

        Rectangle {
            id: emptyPatientInfo

            property alias hovered: dropMouseArea.containsMouse
            property bool dragging: dropMouseArea.drag !== undefined && dropMouseArea.drag.active

            height: patientInfo.height
            width: patientInfo.width

            Rectangle {
                property double min_width: Math.max(textItem.width, dropFileText.width) + 20

                anchors.centerIn: parent
                width: Math.max(parent.width * 2 / 3, min_width)
                height: Math.max(parent.height * 2 / 3, min_width)
                color: "white"
                border.width: 10
                radius: 10
                border.color: hovered ? "aqua" : "lightsteelblue"

                Column {
                    anchors.centerIn: parent

                    Text {
                        id: textItem

                        anchors.horizontalCenter: parent.horizontalCenter
                        text: translate.tr("k_no_patient")
                    }

                    Text {
                        id: dropFileText

                        anchors.horizontalCenter: parent.horizontalCenter
                        text: translate.phrase("k_p_drop_patient_file")
                    }

                }

                MouseArea {
                    id: dropMouseArea

                    anchors.fill: parent
                    hoverEnabled: true
                }

                DropArea {
                    anchors.fill: parent
                    onDropped: function(drop) {
                        mainBridge.load_file(drop.text);
                    }
                }

            }

        }

    }

    Component {
        id: horizontalBarGraph

        ColumnLayout {
            id: barGraphContainer

            property var graph_data: patient.get_bcn_bio_graph_data()

            spacing: 10

            Repeater {
                model: graph_data

                delegate: RBarGraph {
                    title: modelData.param
                    minValue: modelData.actualLowerValue
                    maxValue: modelData.actualUpperValue
                    value: modelData.actualCurrentValue
                    median: modelData.actualMedianValue
                    errorLow: modelData.actualLowerValue
                    errorHigh: modelData.actualUpperValue
                }

            }

            ReturnButton {
            }

        }

    }

    Component {
        id: radarCanvas

        ColumnLayout {
            RadarCanvas {
                values: patient.get_bcn_bio_graph_data().map((data) => {
                    data.currentValue = data.actualCurrentValue / data.actualUpperValue;
                    if (data.currentValue < 0)
                        return 0;
                    else if (data.currentValue > 1)
                        return 1;
                    else
                        return data.currentValue;
                })
                labels: patient.get_bcn_bio_graph_data().map((data) => {
                    return data.param;
                })
            }

            ReturnButton {
            }

        }

    }

    Component {
        id: graphSelector

        ColumnLayout {
            Layout.fillWidth: true
            Layout.fillHeight: true

            RowLayout {
                Layout.fillWidth: true

                Button {
                    Layout.fillWidth: true
                    text: translate.phrase("k_bar_graph")
                    onClicked: {
                        patientLoader.sourceComponent = horizontalBarGraph;
                    }
                }

                Button {
                    Layout.fillWidth: true
                    text: translate.phrase("k_radar_graph")
                    onClicked: {
                        patientLoader.sourceComponent = radarCanvas;
                    }
                }

            }

        }

    }

    component ReturnButton: Button {
        text: translate.phrase("k_return")
        Layout.fillWidth: true
        onClicked: {
            patientLoader.sourceComponent = patientInfoComponent;
        }
    }

}
