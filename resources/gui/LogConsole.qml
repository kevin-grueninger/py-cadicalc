import QtQuick 2.15
import QtQuick.Controls 2.15
import "." as Gui
import "./Style"

Rectangle {
    id: logConsole    // Properties for styling
    property color backgroundColor: Style.panel.backgroundColor
    property color borderColor: Style.panel.borderColor
    property color textColor: Style.textColor
    
    function color_by_type(type) {
        switch (type) {
        case "INFO":
            return textColor;
        case "WARNING":
            return "#FFA500"; // Warning color (orange)
        case "ERROR":
            return "#FF0000"; // Danger color (red)
        case "DEBUG":
            return "#0078d7"; // Info color (blue)
        default:
            return textColor;
        }
    }

    width: parent.width
    height: parent.height
    color: backgroundColor
    border.color: borderColor
    border.width: Style.borderWidth
    ListView {        width: parent.width
        height: parent.height
        model: logModel
        clip: true
        
        delegate: Rectangle {
            width: parent ? parent.width : 0
            height: Style.table.rowHeight
            color: index % 2 === 0 ? (Style.table.alternateRowColor || "#f9f9f9") : backgroundColor
            border.color: borderColor
            border.width: Style.borderWidth

            Text {
                text: model.text
                anchors.left: parent.left
                anchors.leftMargin: Style.defaultPadding
                anchors.verticalCenter: parent.verticalCenter
                color: logConsole.color_by_type(model.type)
                font.family: Style.fontFamily
                font.pixelSize: Style.fontSizeDefault
            }
        }
    }
}
