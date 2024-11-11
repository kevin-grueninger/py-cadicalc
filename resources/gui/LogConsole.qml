import QtQuick 2.0
import QtQuick.Controls 2.15

Rectangle {
    id: logConsole

    function color_by_type(type) {
        switch (type) {
        case "INFO":
            return "black";
        case "WARNING":
            return "orange";
        case "ERROR":
            return "red";
        case "DEBUG":
            return "blue";
        default:
            return "black";
        }
    }

    width: parent.width
    height: parent.height
    color: "#f0f0f0"

    ListView {
        width: parent.width
        height: parent.height
        model: logModel

        delegate: Rectangle {
            width: parent ? parent.width : 0
            height: 20
            color: "lightgray"
            border.color: "black"
            border.width: 1

            Text {
                text: model.text
                anchors.left: parent.left
                anchors.leftMargin: 10
                anchors.verticalCenter: parent.verticalCenter
                color: logConsole.color_by_type(model.type)
            }

        }

    }

}
