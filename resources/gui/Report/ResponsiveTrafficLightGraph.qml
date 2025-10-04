pragma ComponentBehavior: Bound
import QtQuick 2.15
import QtQuick.Controls 2.15
import QtQuick.Layouts 1.15
import "../" as Gui

ScrollView {
    anchors.fill: parent
    clip: true
    
    property var graphParameters: []
    property int itemsPerRow: Math.max(1, Math.floor(width / 180))
    property int optimalItemHeight: Math.max(100, Math.min(160, (height - 40) / Math.ceil(parameterData.length / itemsPerRow)))
    
    // Store computed data to avoid recalculation
    property var parameterData: {
        if (!graphParameters || graphParameters.length === 0) return [];
        
        // Use the parent Report's getParameterData function
        var reportComponent = findReportComponent();
        if (reportComponent && reportComponent.getParameterData) {
            return reportComponent.getParameterData(graphParameters);
        }
        
        // Fallback implementation
        return getParameterDataFallback(graphParameters);
    }
    
    function findReportComponent() {
        var component = parent;
        while (component) {
            if (component.objectName === "reportMain" || component.getParameterData) {
                return component;
            }
            component = component.parent;
        }
        return null;
    }

    function getParameterDataFallback(parameters) {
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

    Item {
        width: parent.width
        implicitHeight: responsiveTrafficGrid.implicitHeight + 40

        GridLayout {
            id: responsiveTrafficGrid
            anchors.left: parent.left
            anchors.right: parent.right
            anchors.top: parent.top
            anchors.margins: Style.defaultPadding
            
            columns: parent.parent.itemsPerRow
            rowSpacing: Style.defaultPadding
            columnSpacing: Style.defaultPadding

            Repeater {
                model: parameterData
                
                delegate: Rectangle {
                    Layout.fillWidth: true
                    Layout.preferredHeight: parent.parent.parent.optimalItemHeight
                    color: "transparent"
                    radius: Style.borderRadius / 2
                    border.color: Style.panel.borderColor
                    border.width: 1

                    Gui.TrafficLight {
                        anchors.fill: parent
                        anchors.margins: Style.smallPadding
                        title: modelData ? (modelData.param || "") : ""
                        value: modelData ? (modelData.currentValue || 0) : 0
                        goodThreshold: modelData ? (modelData.upperBound || 0.8) : 0.8
                        acceptableThreshold: modelData ? (modelData.lowerBound || 0.6) : 0.6
                        
                        // Responsive scaling
                        property real scaleFactor: Math.min(1.0, parent.width / 120)
                        
                        MouseArea {
                            anchors.fill: parent
                            hoverEnabled: true
                            
                            ToolTip {
                                visible: parent.containsMouse
                                text: modelData ? 
                                    (modelData.param + ": " + 
                                     (modelData.currentValue ? modelData.currentValue.toFixed(2) : "N/A") + 
                                     (modelData.unit ? " " + modelData.unit : "") +
                                     (modelData.description ? "\n" + modelData.description : "")) : ""
                                delay: 500
                            }
                        }
                    }
                }
            }
        }
    }
}
