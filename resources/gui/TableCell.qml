import QtQuick 2.15
import QtQuick.Controls 2.15
import QtQuick.Layouts 2.15

Rectangle {
    id: cell

    property string text: ""

    color: "#0000FF"
    border.color: "#000000"
    border.width: 3

    MouseArea {
        anchors.fill: parent
        hoverEnabled: true
        // onEntered: {
        //     parent.border.color = "#FF0000";
        //     text.color = "#FF0000";
        // }
        // onExited: {
        //     parent.border.color = "#000000";
        //     text.color = "#000000";
        // }

        Text {
            id: text

            text: cell.text
            anchors.left: parent.left
            anchors.leftMargin: 10
            anchors.verticalCenter: parent.verticalCenter
            // color: "#000000"
        }

    }

}
