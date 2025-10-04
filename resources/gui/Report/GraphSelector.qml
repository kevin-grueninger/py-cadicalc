pragma ComponentBehavior: Bound
import QtQuick 2.15
import QtQuick.Controls 2.15
import QtQuick.Layouts 1.15
import "../Base" as Base
import "../" as Gui

Gui.ContentRect {
    id: graphSelector
    
    property var graphList: ["Bar", "Radar", "Gauge", "TrafficLight"]
    property var selectedParameters: []
    fillParentWidth: false
    
    signal parametersChanged(var newParameters)
    
    function getParameterData(parameters) {
        if (!parameters || parameters.length === 0) return [];
        
        const data = [];
        for (let i = 0; i < parameters.length; i++) {
            const param = parameters[i];
            if (mainBridge && mainBridge.get_parameter_info) {
                const info = mainBridge.get_parameter_info(param);
                data.push(info || {
                    param: param,
                    currentValue: 0.5,
                    lowerBound: 0,
                    upperBound: 1,
                    isWithinBounds: true
                });
            } else {
                data.push({
                    param: param,
                    currentValue: 0.5,
                    lowerBound: 0,
                    upperBound: 1,
                    isWithinBounds: true
                });
            }
        }
        return data;
    }

    ColumnLayout {
        anchors.fill: parent
        spacing: Style.defaultPadding

        // Enhanced graph type selection with visual indicators
        Rectangle {
            Layout.fillWidth: true
            Layout.preferredHeight: graphControlsLayout.implicitHeight + Style.smallPadding * 2
            color: Style.panel.backgroundColor
            border.color: Style.panel.borderColor
            border.width: 1
            radius: Style.borderRadius / 2

            RowLayout {
                id: graphControlsLayout
                anchors.fill: parent
                anchors.margins: Style.smallPadding
                spacing: Style.defaultPadding

                // Graph type selector with enhanced styling
                Rectangle {
                    Layout.preferredWidth: 200
                    Layout.preferredHeight: Style.inputFieldHeight
                    color: Style.fieldBackgroundColor
                    border.color: graphTypeSelector.activeFocus ? Style.accentColor : Style.borderColor
                    border.width: 1
                    radius: Style.borderRadius / 2

                    Base.CComboBox {
                        id: graphTypeSelector
                        anchors.fill: parent
                        anchors.margins: 2
                        model: graphSelector.graphList
                        currentIndex: 0
                        background: Rectangle { color: "transparent" }
                        onCurrentIndexChanged: {
                            console.log("Selected graph type:", graphTypeSelector.currentText);
                        }
                    }
                }

                // Enhanced parameter selection button
                Rectangle {
                    Layout.preferredWidth: 150
                    Layout.preferredHeight: Style.inputFieldHeight
                    color: selectParametersButton.pressed ? Style.accentColor : Style.button.backgroundColor
                    border.color: Style.button.borderColor
                    border.width: 1
                    radius: Style.borderRadius / 2

                    Base.CButton {
                        id: selectParametersButton
                        anchors.fill: parent
                        anchors.margins: 1
                        text: translate.tr("k_select_parameters")
                        background: Rectangle { color: "transparent" }
                        onClicked: selectParametersPopup.open()
                    }
                }

                Item { Layout.fillWidth: true }

                // Parameter count indicator
                Rectangle {
                    Layout.preferredWidth: paramCountText.implicitWidth + Style.smallPadding * 2
                    Layout.preferredHeight: Style.inputFieldHeight
                    color: selectedParameters.length > 0 ? Style.accentColor : Style.borderColor
                    radius: Style.borderRadius
                    opacity: 0.8

                    Text {
                        id: paramCountText
                        anchors.centerIn: parent
                        text: selectedParameters.length + " " + translate.tr("k_params")
                        color: "white"
                        font.pixelSize: Style.fontSizeSmall
                        font.bold: true
                    }
                }
            }
        }

        // Enhanced parameter tags with responsive flow layout
        ScrollView {
            Layout.fillWidth: true
            Layout.preferredHeight: Math.min(80, selectedParameters.length > 0 ? 
                Math.ceil(selectedParameters.length / Math.floor(width / 120)) * 30 : 0)
            visible: selectedParameters.length > 0
            clip: true

            Flow {
                width: parent.width
                spacing: Style.smallMargin
                
                Repeater {
                    model: selectedParameters

                    Rectangle {
                        width: Math.min(paramText.implicitWidth + 20, 150)
                        height: 26
                        color: Style.accentColor
                        radius: 13
                        border.color: Style.borderColor
                        border.width: 1
                        
                        // Hover effect
                        MouseArea {
                            id: paramHoverArea
                            anchors.fill: parent
                            hoverEnabled: true
                            onEntered: parent.color = Qt.darker(Style.accentColor, 1.1)
                            onExited: parent.color = Style.accentColor
                            onClicked: {
                                var index = selectedParameters.indexOf(modelData);
                                if (index !== -1) {
                                    selectedParameters.splice(index, 1);
                                    graphSelector.parametersChanged(selectedParameters);
                                }
                            }
                            cursorShape: Qt.PointingHandCursor
                        }
                        
                        Text {
                            id: paramText
                            anchors.centerIn: parent
                            text: modelData
                            font.pixelSize: Style.fontSizeSmall
                            color: "white"
                            elide: Text.ElideRight
                            maximumLineCount: 1
                        }
                    }
                }
            }
        }
        
        // Enhanced graph display with responsive scaling
        Rectangle {
            Layout.fillWidth: true
            Layout.fillHeight: true
            Layout.minimumHeight: 200
            color: "transparent"
            border.color: selectedParameters.length > 0 ? Style.borderColor : "transparent"
            border.width: selectedParameters.length > 0 ? 1 : 0
            radius: Style.borderRadius
            visible: selectedParameters.length > 0

            Loader {
                id: graphLoader
                anchors.fill: parent
                anchors.margins: selectedParameters.length > 0 ? 8 : 0
                
                // Properly pass parameters to child components
                onLoaded: {
                    if (item && item.hasOwnProperty("graphParameters")) {
                        item.graphParameters = selectedParameters;
                    }
                }
                
                sourceComponent: {
                    if (selectedParameters.length === 0) return null;
                    
                    switch(graphTypeSelector.currentText) {
                        case "Bar": return responsiveBarGraph;
                        case "Radar": return responsiveRadarCanvas;
                        case "Gauge": return responsiveGaugeCanvas;
                        case "TrafficLight": return responsiveTrafficLightCanvas;
                        default: return null;
                    }
                }
                
                // Update parameters when selection changes
                Connections {
                    target: graphSelector
                    function onParametersChanged(newParameters) {
                        if (graphLoader.item && graphLoader.item.hasOwnProperty("graphParameters")) {
                            graphLoader.item.graphParameters = newParameters;
                        }
                    }
                }
            }
        }
    }

    // Enhanced parameter selection popup
    Popup {
        id: selectParametersPopup
        modal: true
        closePolicy: Popup.CloseOnPressOutside | Popup.CloseOnEscape
        width: 420
        height: 450
        x: (parent.width - width) / 2
        y: (parent.height - height) / 2

        background: Rectangle {
            color: Style.backgroundColor
            border.color: Style.panel.borderColor
            border.width: 2
            radius: Style.borderRadius
        }

        contentItem: ColumnLayout {
            spacing: Style.defaultPadding

            Rectangle {
                Layout.fillWidth: true
                Layout.preferredHeight: 50
                color: Style.panel.backgroundColor
                radius: Style.borderRadius / 2

                Text {
                    anchors.centerIn: parent
                    text: translate.tr("k_select_parameters_for_graph")
                    font.bold: true
                    font.pixelSize: Style.fontSizeMedium
                    color: Style.textColor
                }
            }

            ScrollView {
                Layout.fillWidth: true
                Layout.fillHeight: true
                clip: true
                
                ListView {
                    id: parametersListView
                    model: mainBridge ? mainBridge.get_patient_keys() : []
                    spacing: 2
                    
                    delegate: Rectangle {
                        required property var modelData
                        width: parametersListView.width
                        height: 35
                        color: checkBox.checked ? Style.highlightColor : 
                               (checkBoxArea.containsMouse ? Style.panel.backgroundColor : "transparent")
                        radius: Style.borderRadius / 2

                        MouseArea {
                            id: checkBoxArea
                            anchors.fill: parent
                            hoverEnabled: true
                            onClicked: checkBox.toggle()
                        }

                        CheckBox {
                            id: checkBox
                            anchors.verticalCenter: parent.verticalCenter
                            anchors.left: parent.left
                            anchors.leftMargin: Style.defaultPadding
                            text: modelData
                            checked: selectedParameters.indexOf(modelData) !== -1
                            font.pixelSize: Style.fontSizeDefault
                            
                            onCheckedChanged: {
                                if (checked) {
                                    if (selectedParameters.indexOf(modelData) === -1) {
                                        selectedParameters.push(modelData);
                                        graphSelector.parametersChanged(selectedParameters);
                                    }
                                } else {
                                    var index = selectedParameters.indexOf(modelData);
                                    if (index !== -1) {
                                        selectedParameters.splice(index, 1);
                                        graphSelector.parametersChanged(selectedParameters);
                                    }
                                }
                            }
                        }
                    }
                }
            }

            Rectangle {
                Layout.fillWidth: true
                Layout.preferredHeight: 40
                color: Style.panel.backgroundColor
                radius: Style.borderRadius / 2

                RowLayout {
                    anchors.fill: parent
                    anchors.margins: Style.smallPadding

                    Text {
                        text: "Selected: " + selectedParameters.length
                        color: Style.textColor
                        font.pixelSize: Style.fontSizeSmall
                    }

                    Item { Layout.fillWidth: true }

                    Base.CButton {
                        text: translate.tr("k_close")
                        onClicked: selectParametersPopup.close()
                    }
                }
            }
        }
    }

    // Graph Components - Include the responsive graph components here
    Component {
        id: responsiveBarGraph
        ResponsiveBarGraph {
            graphParameters: selectedParameters
        }
    }

    Component {
        id: responsiveRadarCanvas
        ResponsiveRadarGraph {
            graphParameters: selectedParameters
        }
    }

    Component {
        id: responsiveGaugeCanvas
        ResponsiveGaugeGraph {
            graphParameters: selectedParameters
        }
    }

    Component {
        id: responsiveTrafficLightCanvas
        ResponsiveTrafficLightGraph {
            graphParameters: selectedParameters
        }
    }
}
