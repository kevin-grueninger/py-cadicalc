import QtQuick 2.15
import QtQuick.Controls 2.15
import QtQuick.Layouts 2.15

Rectangle {
    id: cell

    property var lines: [] // List of objects with label and line to display
    property bool editable: false
    property var onEditingFinished: textArea.editingFinished
    property var onTextChanged: textArea.textChanged
    property var textColor: textArea.color

    color: "#0000FF"
    border.color: "#000000"
    border.width: 3

    MouseArea {
        anchors.fill: parent
        hoverEnabled: true

        MouseArea {
            id: hoverArea
            anchors.fill: parent
            hoverEnabled: true
            onEntered: cell.color = "#FF0000"
            onExited: cell.color = "#0000FF"
            onClicked: {
                if (cell.editable)
                    textArea.forceActiveFocus()
            }

            ScrollView {
                id: scrollView
                anchors.fill: parent
                anchors.margins: 1
                visible: cell.editable

                TextArea {
                    id: textArea
                    text: cell.lines.map(line => line.text).join("\n")
                    wrapMode: TextArea.Wrap
                    selectByMouse: true
                    color: cell.textColor
                    background: null // Remove default background
                }
            }

            ScrollView {
                id: displayScrollView
                anchors.fill: parent
                anchors.margins: 1
                visible: !cell.editable

                Column {
                    id: linesColumn
                    width: parent.width

                    Repeater {
                        model: cell.lines

                        delegate: Loader {
                            sourceComponent: Row {
                                width: parent.width

                                Text {
                                    text: modelData.label
                                    color: cell.textColor
                                    width: parent.width * 0.2
                                    wrapMode: Text.Wrap
                                }

                                Text {
                                    text: modelData.text
                                    color: cell.textColor
                                    width: parent.width * 0.8
                                    wrapMode: Text.Wrap
                                }
                            }
                        }
                    }
                }
            }
        }
    }
}