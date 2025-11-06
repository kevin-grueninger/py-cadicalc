pragma ComponentBehavior: Bound
import QtQuick 2.15
import QtQuick.Controls 2.15
import QtQuick.Layouts 1.15
import "../" as Gui

Rectangle {
    anchors.fill: parent
    clip: true
    color: "transparent"
    border.color: Style.panel.borderColor
    border.width: 1
    radius: Style.borderRadius

    property var graphParameters: []
    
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

    Gui.RadarCanvas {
        anchors.fill: parent
        anchors.margins: Style.defaultPadding
        
        values: {
            if (!parameterData || parameterData.length === 0) return [];
            return parameterData.map((item) => {
                return item.currentValue !== undefined ? item.currentValue : 0.5;
            });
        }
        
        labels: {
            if (!parameterData || parameterData.length === 0) return [];
            return parameterData.map((item) => item.param || "");
        }
        
        // Responsive scaling based on container size
        property real responsiveScale: Math.min(1.0, Math.min(width / 300, height / 300))
    }
}
