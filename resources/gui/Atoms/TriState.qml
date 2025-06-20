import Gui 1.0
// Tri state Combobox for Optional boolean values
import QtQuick 2.15
import QtQuick.Controls 2.15
import QtQuick.Layouts 2.15

Rectangle {
    id: triStateWrapper

    property var model: [k_yes, k_no, k_unknown]
    property var tristateValue: 0
    property var storedValue: tristateValue // Bind storedValue to tristateValue
    property var enabled: true

    color: "transparent"
    width: parent ? Style.minRowWidth : 0
    implicitHeight: Math.max(triStateContentRect.Layout.preferredHeight + (2 * Style.smallMargin), 50)
    // Watch for tristateValue changes to update ComboBox
    onTristateValueChanged: {
        triStateComboBox.currentIndex = tristateValue;
    }
    Component.onCompleted: {
        // Initialize with tristateValue if provided from parent
        triStateComboBox.currentIndex = tristateValue;
    }

    ColumnLayout {
        spacing: Style.smallMargin
        anchors.fill: parent
        anchors.margins: Style.smallMargin

        Rectangle {
            id: triStateContentRect

            objectName: "triStateContentRect"
            color: Style.fieldBackgroundColor
            border.color: Style.borderColor
            border.width: Style.borderWidth
            radius: Style.borderRadius
            Layout.fillWidth: true
            Layout.preferredHeight: Math.max(triStateComboBox.implicitHeight + (2 * Style.defaultPadding), 50)

            ComboBox {
                // tristateValueChanged signal is automatically emitted when tristateValue changes
                // storedValue automatically updates via binding

                id: triStateComboBox

                objectName: "triStateComboBox"
                anchors.fill: parent
                anchors.margins: Style.defaultPadding
                model: triStateWrapper.model
                font.family: Style.fontFamily
                font.pixelSize: Style.fontSizeDefault // Make sure interaction is controlled by enabled property
                enabled: triStateWrapper.enabled
                onCurrentIndexChanged: {
                    triStateWrapper.tristateValue = currentIndex;
                }

                // Style customization
                contentItem: Text {
                    leftPadding: Style.smallPadding
                    text: triStateComboBox.displayText
                    font: triStateComboBox.font
                    color: triStateComboBox.enabled ? Style.textColor : Style.textColorDisabled
                    verticalAlignment: Text.AlignVCenter
                    elide: Text.ElideRight
                }

            }

        }

    }

}
