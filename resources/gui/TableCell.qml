import QtQuick 2.15
import QtQuick.Controls 2.15

Rectangle {
    id: cell

    property string text: ""
    property bool editable: false
    // property var onEditingFinished: textInput.editingFinished
    // property var onTextChanged: textInput.textChanged
    // property var textColor: textInput.color
    property bool fontBold: false

    border.color: "#000000"
    border.width: 1

    MouseArea {
        anchors.fill: parent
        hoverEnabled: true

        Loader {
            id: loader

            anchors.left: parent.left
            anchors.margins: 1
            anchors.verticalCenter: parent.verticalCenter
            anchors.fill: parent
            sourceComponent: {
                if (cell.editable)
                    return textInputComponent;

                return textDisplayComponent;
            }
        }

    }

    Component {
        id: textInputComponent

        TextField {
            id: textInput

            text: cell.text
            visible: cell.editable
            selectByMouse: true // Make text selectable
            color: color
            font.bold: cell.fontBold
        }

    }

    Component {
        id: textDisplayComponent

        Text {
            id: textDisplay

            text: cell.text
            visible: !cell.editable
            font.bold: cell.fontBold
        }

    }

}
