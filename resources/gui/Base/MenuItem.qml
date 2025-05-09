import QtQuick 2.15
import QtQuick.Controls 2.15
import ".." as Gui
import "../"

MenuItem {
    id: baseMenuItem
    
    property string textKey: ""
    
    // Style the menu item
    height: Style.menu.itemHeight
    
    // Background styling
    background: Rectangle {
        implicitHeight: Style.menu.itemHeight
        color: parent.hovered ? Style.menu.backgroundColorHover : "transparent"
    }
    
    // Content styling
    contentItem: Gui.TText {
        key: textKey
        horizontalAlignment: Text.AlignLeft
        verticalAlignment: Text.AlignVCenter
        color: Style.menu.textColor
        font.pixelSize: Style.fontSizeDefault
    }
}
