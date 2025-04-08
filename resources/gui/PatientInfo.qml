// Component for displaying general patient information

import QtQuick 2.15
import QtQuick.Controls 2.15
import QtQuick.Layouts 2.15

Rectangle {
    id: patientInfo

    property alias loaderItem: patientLoader.item
    property var score: patientDataModel.score
    property var graph_source: null

    function loadPatientData() {
        if (patientDataModel.is_loaded)
            patientLoader.sourceComponent = patientInfoComponent;
        else
            patientLoader.sourceComponent = emptyPatientComponent;
    }

    Layout.fillWidth: true
    Layout.fillHeight: true
    Component.onCompleted: {
        if (patientDataModel.is_loaded)
            loadPatientData();

    }

    ScrollView {
        clip: true
        ScrollBar.vertical.policy: ScrollBar.AsNeeded
        ScrollBar.horizontal.policy: ScrollBar.AsNeeded
        width: parent.width

        Loader {
            id: patientLoader

            objectName: "patientLoader"
            sourceComponent: emptyPatientComponent
        }

    }

    Connections {
        function onPatientLoaded() {
            loadPatientData();
        }

        target: patientDataModel
    }

    Component {
        // Displays patient info when a patient is loaded
        id: patientInfoComponent

        ColumnLayout {
            id: patientInfoColumn

            objectName: "patientInfoColumn"
            width: patientInfo.width
            height: 300
            spacing: 10

            PatientGeneralInfo {
                patient: {
                    "name": patientDataModel.name,
                    "age": String(patientDataModel.get_field("age")),
                    "gender": patientDataModel.get_field("sex"),
                    "dob": patientDataModel.dob,
                    "weight": patientDataModel.get_field("weight") + " kg"
                }
                width: parent.width / 3
            }

            GridLayout {
                id: scoreButtons

                Layout.fillWidth: true
                Layout.fillHeight: true
                Layout.alignment: Qt.AlignHCenter
                columns: (parent.width > 400) ? 4 : 1

                Button {
                    text: translate.phrase("k_button_calc_chadsvasc")
                    Layout.fillWidth: true
                    onClicked: {
                        var scoreBridge = patientDataModel.calculate_chadsvasc();
                        patientInfo.score = scoreBridge;
                    }
                }

                BcnBio {
                }

                Button {
                    text: translate.phrase("k_button_calc_smart")
                    Layout.fillWidth: true
                    onClicked: {
                        var scoreBridge = patientDataModel.calculate_smart();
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
                Layout.alignment: Qt.AlignHCenter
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

            }

            RowLayout {
                Layout.fillWidth: true
                Layout.fillHeight: true
                Layout.alignment: Qt.AlignHCenter
                visible: patientInfo.score != undefined

                Button {
                    text: translate.phrase("k_p_clear_score")
                    Layout.fillWidth: true
                    onClicked: {
                        patientDataModel.clear_score();
                    }
                }

            }

            RowLayout {
                id: graphButtons

                Layout.fillWidth: true

                Button {
                    text: translate.tr("k_bar_graph")
                    Layout.fillWidth: true
                    onClicked: {
                        graphLoader.sourceComponent = horizontalBarGraph;
                    }
                }

                Button {
                    text: translate.tr("k_radar_graph")
                    Layout.fillWidth: true
                    onClicked: {
                        graphLoader.sourceComponent = radarCanvas;
                    }
                }

            }

            Rectangle {
                // Layout.fillWidth: true
                // Layout.fillHeight: true
                // anchors.horizontalCenter: parent.horizontalCenter

                id: graphContainer

                // anchors.top: graphButtons.bottom
                width: Math.min(parent.width, parent.height)
                height: Math.min(parent.width, parent.height)

                Loader {
                    id: graphLoader

                    anchors.fill: parent
                    objectName: "graphLoader"
                    sourceComponent: undefined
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
                    objectName: "fileDropArea"
                    anchors.fill: parent
                    onDropped: function(drop) {
                        console.log("Dropped: " + drop.text + " " + JSON.stringify(drop));
                        mainBridge.load_file(drop.text);
                    }
                }

            }

        }

    }

    Component {
        id: horizontalBarGraph

        Column {
            id: barGraphContainer

            property var graph_data: patientDataModel.get_bcn_bio_graph_data()

            anchors.fill: parent
            spacing: 10

            Repeater {
                model: graph_data

                delegate: Rectangle {
                    width: parent.width
                    height: 100

                    RBarGraph {
                        // errorLow: modelData.actualLowerValue
                        // errorHigh: modelData.actualUpperValue

                        title: modelData.param
                        minValue: modelData.actualLowerValue
                        maxValue: modelData.actualUpperValue
                        value: modelData.actualCurrentValue
                        median: modelData.actualMedianValue
                    }

                }

            }

            ReturnButton {
            }

        }

    }

    Component {
        id: radarCanvas

        Column {
            RadarCanvas {
                values: patientDataModel.get_bcn_bio_graph_data().map((data) => {
                    data.currentValue = data.actualCurrentValue / data.actualUpperValue;
                    if (data.currentValue < 0)
                        return 0;
                    else if (data.currentValue > 1)
                        return 1;
                    else
                        return data.currentValue;
                })
                medians: patientDataModel.get_bcn_bio_graph_data().map((data) => {
                    data.medianValue = data.actualMedianValue / data.actualUpperValue;
                    if (data.medianValue < 0)
                        return 0;
                    else if (data.medianValue > 1)
                        return 1;
                    else
                        return data.medianValue;
                })
                labels: patientDataModel.get_bcn_bio_graph_data().map((data) => {
                    return data.param;
                })
            }

            ReturnButton {
            }

        }

    }

    component GraphSelector: Rectangle {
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
        text: translate.tr("k_return")
        Layout.fillWidth: true
        onClicked: {
            patientLoader.sourceComponent = patientInfoComponent;
        }
    }

}
