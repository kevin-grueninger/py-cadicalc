import Cadicalc 1.0
import QtQuick 2.15
import QtQuick.Controls 2.15
import QtQuick.Layouts 2.15

Rectangle {
    id: graphContainer

    property var selectedParameters: []

    function getParameterData(keys) {
        return patientDataModel.get_graph_data(keys);
    }
    anchors.fill: parent

    GridLayout {
        id: graphButtons

        width: parent.width
        height: 50
        columns: width > 400 ? Math.max(1, Math.ceil(graphButtons.children.length)) : 1
        rowSpacing: 5
        columnSpacing: 5
        Layout.fillWidth: true

        Button {
            Layout.fillWidth: true
            onClicked: {
                graphLoader.sourceComponent = null;
                graphLoader.sourceComponent = horizontalBarGraph;
            }

            TText {
                key: "k_bar_graph"
                anchors.centerIn: parent
            }

        }

        Button {
            Layout.fillWidth: true
            onClicked: {
                graphLoader.sourceComponent = null;
                graphLoader.sourceComponent = radarCanvas;
            }

            TText {
                key: "k_radar_graph"
                anchors.centerIn: parent
            }

        }

        Button {
            Layout.fillWidth: true
            onClicked: {
                graphLoader.sourceComponent = null;
                graphLoader.sourceComponent = gaugeCanvas;
            }

            TText {
                key: "k_gauge_graph"
                anchors.centerIn: parent
            }

        }

        Button {
            Layout.fillWidth: true
            onClicked: {
                selectParametersPopup.open();
            }

            TText {
                key: "k_select_parameters"
                anchors.centerIn: parent
            }

            SelectedParametersPopup {
                id: selectParametersPopup
            }

        }

    }

    GridLayout {
        id: selectedParametersGrid

        columns: width > 400 ? 1 : 2
        rowSpacing: 5
        columnSpacing: 5
        width: parent.width / 4 - 10

        Repeater {
            model: graphContainer.selectedParameters

            delegate: TText {
                key: modelData
                font.pixelSize: 12
                color: "black"
            }

        }

    }

    ScrollView {
        id: graphScrollView

        width: parent.width
        height: parent.height - graphButtons.height - 10
        
        
        anchors.top: graphButtons.bottom

        Loader {
            id: graphLoader

            anchors.fill: parent
            sourceComponent: undefined
        }

    }

    Component {
        id: horizontalBarGraph

        Column {
            id: barGraphContainer

            anchors.centerIn: parent
            
            height: parent.height
            
            // anchors.horizontalCenter: parent.horizontalCenter
            // anchors.margins: 10
            spacing: 10

            Repeater {
                model: getParameterData(graphContainer.selectedParameters)
                width: parent.width
                height: parent.height

                delegate: Rectangle {
                    width: parent.width
                    height: 100

                    RBarGraph {
                        // errorLow: modelData.actualLowerValue
                        // errorHigh: modelData.actualUpperValue

                        width: parent.width
                        title: modelData.param
                        minValue: modelData.actualLowerValue
                        maxValue: modelData.actualUpperValue
                        value: modelData.actualCurrentValue
                        median: modelData.actualMedianValue
                    }

                }

            }

        }

    }

    Component {
        id: radarCanvas

        Rectangle {
            width: parent.width
            height: parent.height

            RadarCanvas {
                width: parent.width
                height: parent.height
                values: getParameterData(graphContainer.selectedParameters).map((data) => {
                    data.currentValue = data.actualCurrentValue / data.actualUpperValue;
                    if (data.currentValue < 0)
                        return 0;
                    else if (data.currentValue > 1)
                        return 1;
                    else
                        return data.currentValue;
                })
                medians: getParameterData(graphContainer.selectedParameters).map((data) => {
                    data.medianValue = data.actualMedianValue / data.actualUpperValue;
                    if (data.medianValue < 0)
                        return 0;
                    else if (data.medianValue > 1)
                        return 1;
                    else
                        return data.medianValue;
                })
                labels: getParameterData(graphContainer.selectedParameters).map((data) => {
                    return data.param;
                })
            }

        }

    }

    Component {
        id: gaugeCanvas

        GridLayout {
            anchors.fill: parent
            columns: 4
            rowSpacing: 10
            columnSpacing: 10

            Repeater {
                model: getParameterData(graphContainer.selectedParameters)

                delegate: GaugeGraph {
                    width: graphScrollView.width / 4 - 10
                    height: graphScrollView.height / 2 - 10
                    title: modelData.param
                    minValue: modelData.actualLowerValue
                    maxValue: modelData.actualUpperValue
                    value: modelData.actualCurrentValue
                    median: modelData.actualMedianValue
                    errorLow: modelData.actualLowerValue
                    errorHigh: modelData.actualUpperValue
                }

            }

        }

    }

    component SelectedParametersPopup: Popup {
        modal: true
        closePolicy: Popup.CloseOnPressOutside | Popup.CloseOnEscape
        width: 400
        height: 400

        contentItem: ListView {
            id: selectParametersListView

            model: mainBridge.get_patient_keys()
            spacing: 5
            clip: true
            implicitHeight: contentHeight

            Connections {
                target: translate
                onLanguageChanged: {
                    for (var i = 0; i < selectParametersListView.model.count; i++) {
                        var item = selectParametersListView.itemAtIndex(i);
                        if (item)
                            item.contentItem.text = translate.tr(item.modelData);

                    }
                }
            }

            delegate: ItemDelegate {

                contentItem: CheckBox {
                    id: checkBox

                    text: modelData
                    checked: selectedParameters.indexOf(modelData) !== -1
                    onCheckedChanged: {
                        console.log("Checkbox clicked: " + modelData + " checked: " + checked);
                        if (checked) {
                            selectedParameters.push(modelData);
                        } else {
                            var index = selectedParameters.indexOf(modelData);
                            if (index !== -1)
                                selectedParameters.splice(index, 1);

                        }
                        console.log("Selected parameters: " + selectedParameters);
                    }
                }

            }

        }

    }

}
