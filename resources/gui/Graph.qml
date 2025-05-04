import Cadicalc 1.0
import QtQuick 2.15
import QtQuick.Controls 2.15
import QtQuick.Layouts 2.15

Rectangle {
    id: graphContainer

    enum GraphMode {
        Score = 0,
        Medical,
        None
    }

    property var selectedParameters: []
    property int graphMode: Graph.GraphMode.None

    function getParameterData(keys) {
        return patientDataModel.get_graph_data(keys);
    }

    anchors.fill: parent

    GridLayout {
        id: graphButtons

        width: parent.width
        implicitHeight: 40 * Math.ceil(children.length / columns)
        columns: width > 800 ? 6 : (width > 600 ? 3 : 2)
        rowSpacing: 5
        columnSpacing: 5
        anchors.left: parent.left
        anchors.right: parent.right
        anchors.top: parent.top

        // Bar Graph Button
        Button {
            Layout.fillWidth: true
            Layout.preferredHeight: 40
            Layout.columnSpan: 1
            
            TText {
                key: "k_bar_graph"
                anchors.centerIn: parent
            }
            
            onClicked: {
                graphLoader.sourceComponent = null;
                graphLoader.sourceComponent = horizontalBarGraph;
            }
        }

        // Radar Graph Button
        Button {
            Layout.fillWidth: true
            Layout.preferredHeight: 40
            Layout.columnSpan: 1
            
            TText {
                key: "k_radar_graph"
                anchors.centerIn: parent
            }
            
            onClicked: {
                graphLoader.sourceComponent = null;
                graphLoader.sourceComponent = radarCanvas;
            }
        }

        // Gauge Graph Button
        Button {
            Layout.fillWidth: true
            Layout.preferredHeight: 40
            Layout.columnSpan: 1
            
            TText {
                key: "k_gauge_graph"
                anchors.centerIn: parent
            }
            
            onClicked: {
                graphLoader.sourceComponent = null;
                graphLoader.sourceComponent = gaugeCanvas;
            }
        }

        // Traffic Light Graph Button
        Button {
            Layout.fillWidth: true
            Layout.preferredHeight: 40
            Layout.columnSpan: 1
            
            TText {
                key: "k_traffic_light_graph"
                anchors.centerIn: parent
            }
            
            onClicked: {
                graphLoader.sourceComponent = null;
                graphLoader.sourceComponent = trafficLightCanvas;
            }
        }

        // Select Parameters Button
        Button {
            Layout.fillWidth: true
            Layout.preferredHeight: 40
            Layout.columnSpan: 1
            
            TText {
                key: "k_select_parameters"
                anchors.centerIn: parent
            }
            
            onClicked: {
                selectParametersPopup.open();
            }
        }

        // Graph Mode Toggle Buttons
        Rectangle {
            id: graphModeContainer
            Layout.fillWidth: true
            Layout.preferredHeight: 40
            Layout.columnSpan: 1
            color: "transparent"
            
            ButtonGroup {
                id: graphModeButtonGroup
            }
            
            Row {
                id: graphModeRow
                anchors.fill: parent
                spacing: 0
                
                // Score Mode Button
                Button {
                    id: scoreModeButton
                    width: parent.width / 2
                    height: parent.height
                    checkable: true
                    checked: graphContainer.graphMode === Graph.GraphMode.Score
                    ButtonGroup.group: graphModeButtonGroup
                    
                    contentItem: TText {
                        key: "k_select_graph_mode_score"
                        anchors.centerIn: parent
                    }
                    
                    background: Rectangle {
                        color: scoreModeButton.checked ? scoreModeButton.down ? "#d0d0d0" : "#e0e0e0" : "#f0f0f0"
                        border.color: "#c0c0c0"
                        border.width: 1
                        radius: 4
                        
                        // Only round the left corners
                        Rectangle {
                            anchors.right: parent.right
                            anchors.top: parent.top
                            anchors.bottom: parent.bottom
                            width: parent.radius
                            color: parent.color
                        }
                    }
                    
                    onClicked: {
                        graphLoader.sourceComponent = null;
                        graphContainer.graphMode = Graph.GraphMode.Score;
                    }
                }
                
                // Medical Mode Button
                Button {
                    id: medicalModeButton
                    width: parent.width / 2
                    height: parent.height
                    checkable: true
                    checked: graphContainer.graphMode === Graph.GraphMode.Medical
                    ButtonGroup.group: graphModeButtonGroup
                    
                    contentItem: TText {
                        key: "k_select_graph_mode_medical"
                        anchors.centerIn: parent
                    }
                    
                    background: Rectangle {
                        color: medicalModeButton.checked ? medicalModeButton.down ? "#d0d0d0" : "#e0e0e0" : "#f0f0f0"
                        border.color: "#c0c0c0"
                        border.width: 1
                        radius: 4
                        
                        // Only round the right corners
                        Rectangle {
                            anchors.left: parent.left
                            anchors.top: parent.top
                            anchors.bottom: parent.bottom
                            width: parent.radius
                            color: parent.color
                        }
                    }
                    
                    onClicked: {
                        graphLoader.sourceComponent = null;
                        graphContainer.graphMode = Graph.GraphMode.Medical;
                    }
                }
            }
        }
    }

    SelectedParametersPopup {
        id: selectParametersPopup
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
        anchors.top: graphButtons.bottom
        anchors.bottom: parent.bottom
        anchors.left: parent.left
        anchors.right: parent.right
        anchors.topMargin: 10

        Loader {
            id: graphLoader

            anchors.fill: parent
            sourceComponent: undefined
        }

    }

    Component {
        id: horizontalBarGraph

        ScrollView {
            id: barGraphScrollView
            anchors.fill: parent
            clip: true
            
            Item {
                // Constrain width to the actual ScrollView width
                width: barGraphScrollView.width
                implicitHeight: barColumnLayout.implicitHeight + 40
                
                ColumnLayout {
                    id: barColumnLayout
                    anchors.left: parent.left
                    anchors.right: parent.right
                    anchors.top: parent.top
                    anchors.margins: 20
                    spacing: 20
                    
                    Repeater {
                        model: getParameterData(graphContainer.selectedParameters)
                        
                        delegate: Rectangle {
                            Layout.fillWidth: true
                            Layout.minimumHeight: 100
                            Layout.preferredHeight: 100
                            color: "transparent"
                            
                            RBarGraph {
                                anchors.fill: parent
                                anchors.leftMargin: 10
                                anchors.rightMargin: 10
                                title: modelData.param
                                minValue: modelData.actualLowerValue
                                maxValue: modelData.actualUpperValue
                                value: modelData.actualCurrentValue
                                median: modelData.actualMedianValue
                            }
                        }
                    }
                    
                    // Bottom spacer
                    Item {
                        Layout.fillWidth: true
                        Layout.preferredHeight: 20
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

        Item {
            anchors.fill: parent
            
            GridLayout {
                anchors.fill: parent
                // Make columns responsive based on available width
                columns: {
                    if (width > 1200) return 6;
                    if (width > 900) return 5;
                    if (width > 700) return 4;
                    if (width > 500) return 3;
                    if (width > 300) return 2;
                    return 1;
                }
                rowSpacing: 20
                columnSpacing: 20
                
                Repeater {
                    model: getParameterData(graphContainer.selectedParameters)

                    delegate: Item {
                        Layout.fillWidth: true
                        Layout.fillHeight: true
                        Layout.minimumHeight: 150
                        Layout.minimumWidth: 140
                        Layout.preferredHeight: 200
                        
                        GaugeGraph {
                            anchors.fill: parent
                            anchors.margins: 5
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
    }

    Component {
        id: trafficLightCanvas

        Item {
            anchors.fill: parent
            
            GridLayout {
                anchors.fill: parent
                // Make columns responsive based on available width
                columns: {
                    if (width > 1200) return 6;
                    if (width > 900) return 5;
                    if (width > 700) return 4;
                    if (width > 500) return 3;
                    if (width > 300) return 2;
                    return 1;
                }
                rowSpacing: 20
                columnSpacing: 20
                
                Repeater {
                    model: getParameterData(graphContainer.selectedParameters)

                    delegate: Item {
                        Layout.fillWidth: true
                        Layout.fillHeight: true
                        Layout.minimumHeight: 150
                        Layout.minimumWidth: 120
                        Layout.preferredHeight: 180
                        
                        TrafficLight {
                            anchors.fill: parent
                            anchors.margins: 5
                            title: modelData.param
                            value: modelData.actualCurrentValue
                            goodThreshold: modelData.actualMedianValue
                            acceptableThreshold: modelData.actualMedianValue * 0.75
                        }
                    }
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
                        if (checked) {
                            selectedParameters.push(modelData);
                        } else {
                            var index = selectedParameters.indexOf(modelData);
                            if (index !== -1)
                                selectedParameters.splice(index, 1);

                        }
                    }
                }

            }

        }

    }

}
