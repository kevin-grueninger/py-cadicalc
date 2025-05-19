import Cadicalc 1.0
import QtQuick 2.15
import QtQuick.Layouts 2.15

import Gui 1.0


Rectangle {
    id: antiplateletTherapy

    property var dict
    property bool editable: true

    signal valueChanged(var value)

    color: Style.panel.backgroundColor
    border.width: Style.panel.borderWidth
    border.color: Style.panel.borderColor
    radius: Style.panel.borderRadius
    // fill the Loader’s width, inset by two paddings
    anchors.left: parent.left
    anchors.right: parent.right
    anchors.margins: Style.defaultPadding
    implicitHeight: mainLayout.implicitHeight + (2 * Style.defaultPadding)

    ColumnLayout {
        id: mainLayout

        x: Style.defaultPadding
        y: Style.defaultPadding
        width: parent.width - (2 * Style.defaultPadding)
        spacing: Style.defaultMargin

        RowLayout {
            spacing: Style.defaultMargin
            Layout.fillWidth: true

            TText {
                key: "k_aspirin_dual_antiplatelet"
                font.bold: true
                color: Style.textColor
                Layout.fillWidth: false
                Layout.preferredWidth: 150
            }

            CTextField {
                Layout.fillWidth: true
                Layout.minimumHeight: Style.inputFieldHeight
                text: dict.aspirin_plus_dual_antiplatelet.value

            }

        }

        RowLayout {
            spacing: Style.defaultMargin
            Layout.fillWidth: true

            TText {
                key: "k_aspirin_low_dose_doac"
                font.bold: true
                color: Style.textColor
                Layout.fillWidth: false
                Layout.preferredWidth: 150
            }

            CTextField {
                Layout.fillWidth: true
                Layout.minimumHeight: Style.inputFieldHeight
                text: dict.aspirin_plus_low_dose_doac.value
            }

        }

        RowLayout {
            spacing: Style.defaultMargin
            Layout.fillWidth: true

            TText {
                key: "k_aspirin"
                font.bold: true
                color: Style.textColor
                Layout.fillWidth: false
                Layout.preferredWidth: 150
            }

            CTextField {
                Layout.fillWidth: true
                Layout.minimumHeight: Style.inputFieldHeight
                text: dict.aspirin.value
            }

        }

        RowLayout {
            spacing: Style.defaultMargin
            Layout.fillWidth: true

            TText {
                key: "k_marcumar_falithrom"
                font.bold: true
                color: Style.textColor
                Layout.fillWidth: false
                Layout.preferredWidth: 150
            }

            CTextField {
                Layout.fillWidth: true
                Layout.minimumHeight: Style.inputFieldHeight
                text: dict.marcumar_falithrom.value
                readOnly: !editable
            }

        }

    }

}
