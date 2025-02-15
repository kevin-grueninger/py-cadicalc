// Component for displaying general patient information

import QtQuick 2.15
import QtQuick.Controls 2.15
import QtQuick.Layouts 1.15

Rectangle {
    id: patientInfo

    property var patient: patientDataModel
    property alias loaderItem: patientLoader.item
    property var score: patient.score

    function loadPatientData() {
        if (patient.is_loaded) {
            patientLoader.sourceComponent = patientInfoComponent;
            patientLoader.item.name = translate.tr("k_name") + ": " + patient.name;
            patientLoader.item.age = translate.tr("k_age") + ": " + String(patient.get_field("age"));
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
    // Add the radar graph here

    RadarCanvas {
        id: radarGraph

        Layout.fillWidth: true
        Layout.fillHeight: true
    }

    Component {
        id: patientInfoComponent

        ScrollView {
            property alias info_visibility: patientInfoColumn.visible
            property alias name: patientName.text
            property alias age: patientAge.text
            property alias gender: patientGender.text
            property alias dob: patientDob.text
            property alias weight: patientWeight.text

            width: parent.width
            height: parent.height

            Column {
                id: patientInfoColumn

                spacing: 10
            width: patientInfo.width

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

                GridLayout {
                    // width: parent.width
                    // spacing: 10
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

                    // Button {
                    //     text: translate.phrase("k_button_calc_bcnbio")
                    //     Layout.fillWidth: true
                    //     onClicked: {
                    //         var scoreBridge = patient.calculate_bcnbio();
                    //         patientInfo.score = scoreBridge;
                    //     }
                    // }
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

                    // Add the bar graphs here
                    ScrollView {
                        Layout.fillWidth: true
                        Layout.fillHeight: true
                        Loader {
                            id: barGraphLoader

                            Layout.fillWidth: true
                            sourceComponent: graphSelector
                        }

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

    Component {
        id: horizontalBarGraph

        ColumnLayout {
            id: barGraphContainer

            spacing: 10

            Repeater {
                model: patient.get_bcn_bio_graph_data()

                delegate: HorizontalBarGraph {
                    title: modelData.param
                    lowerValue: modelData.actualLowerValue
                    upperValue: modelData.actualUpperValue
                    currentValue: modelData.actualCurrentValue
                    barColor: "green"
                    upperBarColor: "lightgreen"
                    errorBarLow: modelData.actualMedianValue
                    errorBarHigh: modelData.actualMedianValue
                }

            }

        }

    }

    Component {
        id: radarCanvas

        ColumnLayout {
            RadarCanvas {
                Layout.fillWidth: true
                Layout.fillHeight: true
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
                Component.onCompleted: {
                    console.log("Values: " + values);
                    console.log("Labels: " + labels);
                }
            }

            Button {
                text: translate.phrase("k_return")
                Layout.fillWidth: true
                onClicked: {
                    patientLoader.sourceComponent = patientInfoComponent;
                }
            }

        }

    }

    Component {
        id: graphSelector

        RowLayout {
            Layout.fillWidth: true
            Layout.fillHeight: true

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
