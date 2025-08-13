pragma ComponentBehavior: Bound
import QtQuick 2.15
import QtQuick.Controls 2.15
import QtQuick.Layouts 1.15
import "../Base" as Base

Rectangle {
    id: resizeHandle
    
    property real minHeight: 180
    property real maxHeight: 600
    property Item targetItem: parent
    property ListView parentListView: null
    
    width: parent.width
    height: 10
    anchors.bottom: parent.bottom
    color: "transparent"
    z: 10
    
    Rectangle {
        width: 60
        height: 4
        anchors.centerIn: parent
        color: resizeArea.containsMouse ? Style.accentColor : Style.borderColor
        opacity: resizeArea.containsMouse ? 1.0 : 0.6
        radius: 2
        
        Behavior on color { ColorAnimation { duration: 150 } }
        Behavior on opacity { NumberAnimation { duration: 150 } }
    }
    
    MouseArea {
        id: resizeArea
        anchors.fill: parent
        hoverEnabled: true
        cursorShape: Qt.SizeVerCursor
        preventStealing: true
        propagateComposedEvents: false
        
        property real startY: 0
        property real startHeight: 0
        property bool resizing: false
        
        onPressed: function(mouse) {
            mouse.accepted = true;
            resizing = true;
            startY = mouse.y;
            startHeight = targetItem.height;
            if (parentListView) {
                parentListView.interactive = false;
            }
        }
        
        onPositionChanged: function(mouse) {
            if (pressed && resizing) {
                mouse.accepted = true;
                var newHeight = startHeight + (mouse.y - startY);
                if (newHeight >= minHeight && newHeight <= maxHeight) {
                    targetItem.height = newHeight;
                }
            }
        }
        
        onReleased: function(mouse) {
            mouse.accepted = true;
            resizing = false;
            if (parentListView) {
                parentListView.interactive = parentListView.contentHeight > parentListView.height;
            }
        }
        
        onCanceled: {
            resizing = false;
            if (parentListView) {
                parentListView.interactive = parentListView.contentHeight > parentListView.height;
            }
        }
    }
}
