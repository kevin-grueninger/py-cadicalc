import "../Base"
import Gui 1.0
import QtQuick 2.15
import QtQuick.Controls 2.15
import QtQuick.Layouts 2.15

Popup {
    id: popup

    property int highlightedIndex: -1
    property var delegateModel: null

    y: parent.height
    width: parent.width
    implicitHeight: contentItem.implicitHeight
    padding: 1

    contentItem: ListView {
        clip: true
        implicitHeight: contentHeight
        model: popup.visible ? popup.delegateModel : null
        currentIndex: popup.highlightedIndex

        ScrollIndicator.vertical: ScrollIndicator {
        }

    }

    background: ContentRect {
        color: Style.comboBox.backgroundColor
        border.color: Style.comboBox.borderColor
        border.width: Style.comboBox.borderWidth
        radius: Style.comboBox.borderRadius
    }

}
