import QtQuick 2.15
import QtQuick.Controls 2.15

Rectangle {
    id: cell

    property string text: ""
    property bool editable: false
    property bool fontBold: false

    signal valueChanged(string value)

    border.color: "#000000"
    border.width: 1

    MouseArea {
        anchors.fill: parent
        anchors.verticalCenter: parent.verticalCenter
        hoverEnabled: true

        Loader {
            id: loader

            anchors.fill: parent
            anchors.verticalCenter: parent.verticalCenter
            sourceComponent: {
                if (cell.editable)
                    return textInputComponent;

                return textDisplayComponent;
            }
        }

        HelpOverlay {
            id: helpOverlay

            anchors.fill: parent
        }

    }

    Component {
        id: textInputComponent

        TextField {
            id: textInput

            text: cell.text
            selectByMouse: true // Make text selectable
            color: color
            font.bold: cell.fontBold
            verticalAlignment: Text.AlignVCenter
            Component.onCompleted: {
                textInput.textChanged.connect(function() {
                    cell.text = textInput.text;
                    cell.valueChanged(
                        textInput.text
                    );
                });
            }
        }

    }

    Component {
        id: textDisplayComponent

        Text {
            id: textDisplay

            color: color
            text: cell.text
            font.bold: cell.fontBold
            verticalAlignment: Text.AlignVCenter

            MouseArea {
                anchors.fill: parent
                hoverEnabled: true
                onEntered: helpOverlay.get("sampleKey")
                onExited: helpOverlay.visible = false
            }

        }

    }

}
