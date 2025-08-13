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

    Gui.RadarCanvas {
        anchors.fill: parent
        anchors.margins: Style.defaultPadding
        
        values: {
            var loader = parent.parent;
            var params = loader.graphParameters || [];
            var data = getParameterData(params);
            if (!data || data.length === 0) return [];
            return data.map((item) => {
                return item.currentValue !== undefined ? item.currentValue : 0.5;
            });
        }
        
        labels: {
            var loader = parent.parent;
            var params = loader.graphParameters || [];
            var data = getParameterData(params);
            if (!data || data.length === 0) return [];
            return data.map((item) => item.param || "");
        }
        
        // Responsive scaling based on container size
        property real responsiveScale: Math.min(1.0, Math.min(width / 300, height / 300))
    }
}
