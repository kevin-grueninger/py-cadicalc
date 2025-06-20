import QtQuick 2.15

Rectangle {
    property var values: []
    property var labels: []
    property var selectedParameters: []
    
    width: 200
    height: 200
    border.color: "gray"
    
    Text {
        anchors.centerIn: parent
        text: "Radar: " + labels.length + " points"
    }
}
