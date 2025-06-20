import QtQuick 2.15

Rectangle {
    property string title: ""
    property real value: 0.0
    property string state: "normal"
    property var selectedParameters: []
    property real goodThreshold: 0.8
    property real acceptableThreshold: 0.6
    
    width: 100
    height: 100
    border.color: "gray"
    
    color: {
        if (value >= goodThreshold) return "green"
        else if (value >= acceptableThreshold) return "yellow" 
        else return "red"
    }
    
    Text {
        anchors.centerIn: parent
        text: parent.title
    }
}
