import QtQuick 2.15
import QtQuick.Controls 2.15

Rectangle {
    id: cell

    property string text: ""
    property bool editable: false
    property var onEditingFinished: textInput.editingFinished
    property var onTextChanged: textInput.textChanged
    property var textColor: textInput.color
    property bool fontBold: false


    border.color: "#000000"
    border.width: 3
    MouseArea {
        anchors.fill: parent
        hoverEnabled: true

        MouseArea {
            id: hoverArea

            anchors.fill: parent
            hoverEnabled: true
            onEntered: cell.color = "#6c4b4b"
            onExited: cell.color = "#0000FF"
            onClicked: {
                if (cell.editable)
                    textInput.forceActiveFocus();

            }

            TextField {
                id: textInput

                text: cell.text
                anchors.left: parent.left
                anchors.margins: 1
                anchors.verticalCenter: parent.verticalCenter
                visible: cell.editable
                selectByMouse: true // Make text selectable
                color: color
                font.bold: cell.fontBold
            }

            Text {
                id: textDisplay

                text: cell.text
                anchors.left: parent.left
                anchors.margins: 1
                anchors.verticalCenter: parent.verticalCenter
                visible: !cell.editable
                font.bold: cell.fontBold
            }

        }

    }

}
