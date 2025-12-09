import QtQuick 2.15
import QtQuick.Layouts 2.15
import Gui 1.0

Rectangle {
    id: contentRect

    default property alias data: container.data

    property bool fillParentWidth: true
    property bool fillParentHeight: false

    anchors.left:   fillParentWidth ? parent.left : undefined
    anchors.right:  fillParentWidth ? parent.right : undefined
    anchors.top:    fillParentHeight ? parent.top : undefined
    anchors.bottom: fillParentHeight ? parent.bottom : undefined

    implicitHeight: fillParentHeight ? parent.height : container.childrenRect.height + (2 * Style.defaultPadding)

    Layout.fillWidth:      true
    Layout.fillHeight:     fillParentHeight
    Layout.preferredHeight: fillParentHeight ? -1 : implicitHeight

    color:        Style.panel.backgroundColor
    border.color:  Style.panel.borderColor
    border.width:  Style.panel.borderWidth
    radius:        Style.panel.borderRadius

    Item {
        id: container
        // inset everything by the padding
        anchors.left:   parent.left
        anchors.right:  parent.right
        anchors.top:    parent.top
        anchors.bottom: fillParentHeight ? parent.bottom : undefined
        anchors.margins: Style.defaultPadding
    }
}
