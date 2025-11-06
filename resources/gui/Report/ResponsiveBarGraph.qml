pragma ComponentBehavior: Bound
import QtQuick 2.15
import QtQuick.Controls 2.15
import QtQuick.Layouts 1.15
import "../" as Gui

ScrollView {
    id: responsiveBarScrollView
    anchors.fill: parent
    clip: true
    
    property var graphParameters: []
    property int optimalItemHeight: Math.max(80, Math.min(120, height / Math.max(1, parameterData.length)))
    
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
        width: responsiveBarScrollView.width
        implicitHeight: responsiveBarColumnLayout.implicitHeight + 40

        ColumnLayout {
            id: responsiveBarColumnLayout
            anchors.left: parent.left
            anchors.right: parent.right
            anchors.top: parent.top
            anchors.margins: Style.defaultPadding
            spacing: Style.defaultPadding
            
            Repeater {
                model: responsiveBarScrollView.parameterData
                
                delegate: Rectangle {
                    Layout.fillWidth: true
                    Layout.preferredHeight: responsiveBarScrollView.optimalItemHeight
                    color: "transparent"
                    radius: Style.borderRadius / 2
                    border.color: Style.panel.borderColor
                    border.width: 1

                    Gui.RBarGraph {
                        anchors.fill: parent
                        anchors.margins: Style.smallPadding
                        title: modelData ? (modelData.param || "") : ""
                        value: modelData ? (modelData.currentValue || 0) : 0
                        minValue: modelData ? (modelData.lowerBound || 0) : 0
                        maxValue: modelData ? (modelData.upperBound || 1) : 1
                        color: modelData && modelData.isWithinBounds ? "#4CAF50" : "#F44336"
                        
                        // Responsive text scaling
                        property real scaleFactor: Math.min(1.0, responsiveBarScrollView.width / 400)
                        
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
