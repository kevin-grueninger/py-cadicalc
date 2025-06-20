import "../Base"
import Gui 1.0
import QtQuick 2.15
import QtQuick.Controls 2.15
import QtQuick.Layouts 2.15

Item {
    id: root

    property int highlightedIndex: -1
    property var delegateModel: null
    // Expose popup properties with non-conflicting names
    property alias popup: popup
    property alias popupVisible: popup.visible
    property alias popupOpened: popup.opened

    Popup {
        id: popup

        y: parent.height
        width: parent.width
        implicitHeight: contentItem.implicitHeight
        padding: 1

        contentItem: ListView {
            clip: true
            implicitHeight: contentHeight
            model: popup.visible ? root.delegateModel : null
            currentIndex: root.highlightedIndex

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

}
