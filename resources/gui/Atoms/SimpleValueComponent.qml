import QtQuick 2.15
import QtQuick.Controls 2.15
import QtQuick.Layouts 2.15
import "../" as Gui
import "../Style"

Component {
    id: simpleValueComponent

    Rectangle {
        color: Style.table.backgroundColor
        anchors.fill: parent
        
        ColumnLayout {
            spacing: Style.defaultMargin
            anchors.fill: parent
            anchors.margins: Style.smallMargin
            
            Rectangle {
                color: Style.fieldBackgroundColor
                border.color: Style.borderColor
                border.width: Style.borderWidth
                radius: Style.borderRadius
                Layout.fillWidth: true
                Layout.fillHeight: true
                
                Text {
                    anchors.fill: parent
                    anchors.margins: Style.smallPadding
                    text: valueLoader.item ? valueLoader.item.toString() : ""
                    font.family: Style.fontFamily
                    font.pixelSize: Style.fontSizeDefault
                    color: Style.textColor
                    wrapMode: Text.WordWrap
                    verticalAlignment: Text.AlignVCenter
                    horizontalAlignment: isNumeric(valueLoader.value) ? Text.AlignRight : Text.AlignLeft
                    leftPadding: 10
                    
                    function isNumeric(value) {
                        if (value === null || value === undefined) return false;
                        var num = parseFloat(value);
                        return !isNaN(num) && isFinite(num);
                    }
                }
            }
        }
        
        MouseArea {
            anchors.fill: parent
            onClicked: {
                if (tableItemDelegate.clickable)
                    tableRow.clicked(tableRow);
            }
        }
    }
}
