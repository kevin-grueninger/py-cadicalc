import QtQuick 2.15

Rectangle {
    property string title: ""
    property real value: 0.0
    property real minValue: 0.0
    property real maxValue: 1.0
    property string color: "blue"
    property var selectedParameters: []
    
    width: 200
    height: 100
    border.color: "gray"
    
    Text {
        anchors.centerIn: parent
        text: parent.title + ": " + parent.value
    }
}
