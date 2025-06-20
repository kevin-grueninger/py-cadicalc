pragma Singleton
import QtQuick 2.15

// Mock Cadicalc components for testing
Item {
    component RBarGraph: Rectangle {
        property string title: ""
        property real value: 0.0
        property real minValue: 0.0
        property real maxValue: 1.0
        property string color: "blue"
        
        width: 200
        height: 100
        border.color: "gray"
        
        Text {
            anchors.centerIn: parent
            text: parent.title + ": " + parent.value
        }
    }
    
    component RadarCanvas: Rectangle {
        property var values: []
        property var labels: []
        
        width: 200
        height: 200
        border.color: "gray"
        
        Text {
            anchors.centerIn: parent
            text: "Radar: " + labels.length + " points"
        }
    }
    
    component GaugeGraph: Rectangle {
        property string title: ""
        property real value: 0.0
        property real minValue: 0.0
        property real maxValue: 1.0
        
        width: 150
        height: 150
        border.color: "gray"
        radius: width / 2
        
        Text {
            anchors.centerIn: parent
            text: parent.title
        }
    }
    
    component TrafficLight: Rectangle {
        property string title: ""
        property real value: 0.0
        property real goodThreshold: 0.8
        property real acceptableThreshold: 0.6
        
        width: 80
        height: 200
        border.color: "gray"
        
        Text {
            anchors.centerIn: parent
            text: parent.title
        }
    }
}
