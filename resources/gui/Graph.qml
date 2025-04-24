import Cadicalc 1.0
import QtQuick 2.15
import QtQuick.Controls 2.15
import QtQuick.Layouts 2.15

Rectangle {
    id: graphContainer

    property var selected_parameters: []

    function getParameterData(keys) {
        return patientDataModel.get_graph_data(keys);
    }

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

            Popup {
                id: selectParametersPopup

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
                            checked: selected_parameters.indexOf(modelData) !== -1
                            onCheckedChanged: {
                                console.log("Checkbox clicked: " + modelData + " checked: " + checked);
                                if (checked) {
                                    selected_parameters.push(modelData);
                                } else {
                                    var index = selected_parameters.indexOf(modelData);
                                    if (index !== -1)
                                        selected_parameters.splice(index, 1);

                                }
                            }
                        }

                    }

                }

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
            model: graphContainer.selected_parameters

            delegate: TText {
                key: modelData
                font.pixelSize: 12
                color: "black"
            }

        }

    }

    ScrollView {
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

            anchors.fill: parent
            spacing: 10

            Repeater {
                model: getParameterData(graphContainer.selected_parameters)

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

        }

    }

    Component {
        id: radarCanvas

        Column {
            width: parent.width
            height: parent.height

            RadarCanvas {
                width: parent.width
                height: parent.height
                values: getParameterData(graphContainer.selected_parameters).map((data) => {
                    data.currentValue = data.actualCurrentValue / data.actualUpperValue;
                    if (data.currentValue < 0)
                        return 0;
                    else if (data.currentValue > 1)
                        return 1;
                    else
                        return data.currentValue;
                })
                medians: getParameterData(graphContainer.selected_parameters).map((data) => {
                    data.medianValue = data.actualMedianValue / data.actualUpperValue;
                    if (data.medianValue < 0)
                        return 0;
                    else if (data.medianValue > 1)
                        return 1;
                    else
                        return data.medianValue;
                })
                labels: getParameterData(graphContainer.selected_parameters).map((data) => {
                    return data.param;
                })
            }

        }

    }

    Component {
        id: gaugeCanvas

        GridLayout {
            width: parent.width
            height: parent.height
            columns: 4
            rowSpacing: 10
            columnSpacing: 10
            Component.onCompleted: {
                console.log("Selected parameters: " + JSON.stringify(getParameterData(graphContainer.selected_parameters)));
            }

            Repeater {
                model: getParameterData(graphContainer.selected_parameters)

                delegate: GaugeGraph {
                    width: parent.width / 4 - 10
                    height: parent.height / 2 - 10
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

}
