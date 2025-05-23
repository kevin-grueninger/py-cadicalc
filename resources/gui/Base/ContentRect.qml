import QtQuick 2.15
import QtQuick.Layouts 2.15
import Gui 1.0

Rectangle {
    id: contentRect

    default property alias data: container.data

    property bool fillParentWidth: true

    anchors.left:   fillParentWidth ? parent.left : undefined
    anchors.right:  fillParentWidth ? parent.right : undefined

    implicitHeight: container.childrenRect.height + (2 * Style.defaultPadding)

    Layout.fillWidth:      true
    Layout.preferredHeight: implicitHeight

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
        anchors.margins: Style.defaultPadding
    }
}
