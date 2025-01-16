import QtQuick 2.0
import QtQuick.Layouts 2.15

Rectangle {
    id: barGraph
    property real lowerValue: 0
    property real upperValue: 100
    property real currentValue: 50
    property color barColor: "blue"
    property color upperBarColor: "lightblue"
    property real errorBarLow: 0
    property real errorBarHigh: 0
    property string title: ""
    width: 400
    height: 90

    Column {
        spacing: 5
        width: parent.width

        Text {
            text: barGraph.title
            font.bold: true
            anchors.horizontalCenter: parent.horizontalCenter
        }

        Rectangle {
            width: parent.width
            height: 50

            Rectangle {
                id: lowerBar
                color: barGraph.barColor
                height: parent.height / 2
                width: (barGraph.currentValue - barGraph.lowerValue) / (barGraph.upperValue - barGraph.lowerValue) * parent.width
                anchors.verticalCenter: parent.verticalCenter
            }

            Rectangle {
                id: upperBar
                color: barGraph.upperBarColor
                height: parent.height / 2
                width: (barGraph.upperValue - barGraph.currentValue) / (barGraph.upperValue - barGraph.lowerValue) * parent.width
                anchors.verticalCenter: parent.verticalCenter
                x: lowerBar.width
            }

            Rectangle {
                id: lowerLine
                color: "black"
                width: 2
                height: parent.height
                x: 0
            }

            Rectangle {
                id: upperLine
                color: "black"
                width: 2
                height: parent.height
                x: parent.width - width
            }

            Rectangle {
                id: currentLine
                color: "black"
                width: 2
                height: parent.height
                x: (barGraph.currentValue - barGraph.lowerValue) / (barGraph.upperValue - barGraph.lowerValue) * parent.width - width / 2
            }

            Rectangle {
                id: errorBarLowLine
                color: "black"
                width: 2
                height: parent.height / 4
                x: (barGraph.errorBarLow - barGraph.lowerValue) / (barGraph.upperValue - barGraph.lowerValue) * parent.width - width / 2
                anchors.verticalCenter: parent.verticalCenter
                visible: barGraph.errorBarLow > barGraph.lowerValue
            }

            Rectangle {
                id: errorBarHighLine
                color: "black"
                width: 2
                height: parent.height / 4
                x: (barGraph.errorBarHigh - barGraph.lowerValue) / (barGraph.upperValue - barGraph.lowerValue) * parent.width - width / 2
                anchors.verticalCenter: parent.verticalCenter
                visible: barGraph.errorBarHigh < barGraph.upperValue
            }

            Repeater {
                model: 11
                Rectangle {
                    width: 2
                    height: parent.height / 4
                    color: "black"
                    x: index * parent.width / 10 - width / 2
                    anchors.verticalCenter: parent.verticalCenter
                }
            }
        }

        RowLayout {
            width: parent.width
            spacing: 10
            anchors.horizontalCenter: parent.horizontalCenter

            Text {
                text: "Lower: " + barGraph.lowerValue
            }

            Text {
                text: "Current: " + barGraph.currentValue
                anchors.horizontalCenter: parent.horizontalCenter
            }

            Text {
                text: "Upper: " + barGraph.upperValue
                anchors.right: parent.right
            }
        }
    }
}
