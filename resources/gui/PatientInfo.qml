// Component for displaying general patient information

import QtQuick 2.15
import QtQuick.Controls 2.15
import QtQuick.Layouts 2.15

Rectangle {
    id: patientInfo

    property alias loaderItem: patientLoader.item
    property var score: undefined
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

        Column {
            id: patientInfoColumn

            spacing: 10
            objectName: "patientInfoColumn"
            width: patientInfo.width
            height: implicitHeight

            PatientGeneralInfo {
                id: patientGeneralInfo

                patient: {
                    if (patientDataModel.is_loaded)
                        return {
                        "name": patientDataModel.name,
                        "age": String(patientDataModel.get_field("age")),
                        "gender": patientDataModel.get_field("sex"),
                        "dob": patientDataModel.dob,
                        "weight": patientDataModel.get_field("weight") + " kg"
                    };
                    else
                        return {
                        "name": translate.tr("k_na"),
                        "age": translate.tr("k_na"),
                        "gender": translate.tr("k_na"),
                        "dob": translate.tr("k_na"),
                        "weight": translate.tr("k_na")
                    };
                }
            }

            GridLayout {
                id: scoreButtons

                width: parent.width
                height: implicitHeight
                columns: (parent.width > 400) ? 4 : 1

                CButton {
                    Layout.fillWidth: true
                    height: scoreButtons.columns > 1 ? 30 : 200
                    clip: true
                    onClicked: {
                        var scoreBridge = patientDataModel.calculate_chadsvasc();
                        patientInfo.score = scoreBridge;
                        patientDataModel.scoreChanged();
                    }

                    TText {
                        anchors.centerIn: parent
                        key: "k_button_calc_chadsvasc"
                    }

                }

                BcnBio {
                    height: scoreButtons.columns > 1 ? 30 : 200
                    Layout.fillWidth: true
                }

                CButton {
                    height: scoreButtons.columns > 1 ? 30 : 200
                    clip: true
                    Layout.fillWidth: true
                    onClicked: {
                        var scoreBridge = patientDataModel.calculate_smart();
                        patientInfo.score = scoreBridge;
                        patientDataModel.scoreChanged();
                    }

                    TText {
                        anchors.centerIn: parent
                        key: "k_button_calc_smart"
                    }

                }

                CButton {
                    height: scoreButtons.columns > 1 ? 30 : 200
                    clip: true
                    Layout.fillWidth: true

                    TText {
                        anchors.centerIn: parent
                        key: "k_button_calc_smart2"
                    }

                }

            }
            // divider

            Rectangle {
                width: parent.width
                height: 1
                color: "lightgray"
                visible: patientInfo.score != undefined
            }

            ColumnLayout {
                id: scoreLayout

                width: parent.width
                height: implicitHeight
                visible: patientInfo.score != undefined

                RowLayout {
                    Layout.alignment: Qt.AlignHCenter

                    TText {
                        key: "k_score"
                        font.bold: true
                    }

                    Text {
                        id: scoreText

                        text: ""

                        Connections {
                            // if (patientInfo.score !== undefined)
                            //     score.text = String(patientInfo.score.score);

                            function onScoreChanged() {
                                if (patientInfo.score !== undefined)
                                    scoreText.text = patientInfo.score.score;

                            }

                            target: patientDataModel
                        }

                    }

                }

                RowLayout {
                    Layout.alignment: Qt.AlignHCenter

                    TText {
                        key: "k_grade"
                        font.bold: true
                    }

                    Text {
                        id: grade

                        text: ""

                        Connections {
                            function onScoreChanged() {
                                if (patientInfo.score !== undefined)
                                    grade.text = translate.tr("k_grade_" + patientInfo.score.grade.toLowerCase());

                            }

                            target: patientDataModel
                        }

                    }

                }

            }

            RowLayout {
                width: parent.width
                height: implicitHeight
                visible: patientInfo.score != undefined

                Button {
                    Layout.fillWidth: true
                    onClicked: {
                        patientDataModel.clear_score();
                    }

                    TText {
                        anchors.centerIn: parent
                        key: "k_clear_score"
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

                    TText {
                        id: textItem

                        anchors.horizontalCenter: parent.horizontalCenter
                        key: "k_no_patient"
                    }

                    TText {
                        id: dropFileText

                        anchors.horizontalCenter: parent.horizontalCenter
                        key: "k_drop_patient_file"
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

}
