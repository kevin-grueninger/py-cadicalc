import Cadicalc 1.0
import Gui 1.0
import QtQuick 2.15
import QtQuick.Layouts 2.15

ContentRect {
    id: antiplateletTherapy

    property var dict: ({
    })
    property bool editable: true

    signal valueChanged(var value)

    ColumnLayout {
        id: mainLayout

        anchors.left: parent.left
        anchors.right: parent.right
        anchors.top: parent.top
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
                id: aspirinDualField

                Layout.fillWidth: true
                Layout.minimumHeight: Style.inputFieldHeight
                text: dict.aspirin_plus_dual_antiplatelet.value
            }

            Connections {
                target: aspirinDualField

                function onEditingFinished() {
                    if (dict.aspirin_plus_dual_antiplatelet) {
                        dict.aspirin_plus_dual_antiplatelet.value = aspirinDualField.text;
                        dict.qt_type = "AntiplateletTherapy";
                        antiplateletTherapy.valueChanged(dict);
                    }
                }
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
                id: aspirinDoacField

                Layout.fillWidth: true
                Layout.minimumHeight: Style.inputFieldHeight
                text: dict.aspirin_plus_low_dose_doac.value
            }

            Connections {
                target: aspirinDoacField

                function onEditingFinished() {
                    if (dict.aspirin_plus_low_dose_doac) {
                        dict.aspirin_plus_low_dose_doac.value = aspirinDoacField.text;
                        dict.qt_type = "AntiplateletTherapy";
                        antiplateletTherapy.valueChanged(dict);
                    }
                }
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
                id: aspirinField

                Layout.fillWidth: true
                Layout.minimumHeight: Style.inputFieldHeight
                text: dict.aspirin.value
            }

            Connections {
                target: aspirinField

                function onEditingFinished() {
                    if (dict.aspirin) {
                        dict.aspirin.value = aspirinField.text;
                        dict.qt_type = "AntiplateletTherapy";
                        antiplateletTherapy.valueChanged(dict);
                    }
                }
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
                id: marcumarField

                Layout.fillWidth: true
                Layout.minimumHeight: Style.inputFieldHeight
                text: dict.marcumar_falithrom.value
                readOnly: !editable
            }

            Connections {
                target: marcumarField

                function onEditingFinished() {
                    if (dict.marcumar_falithrom) {
                        dict.marcumar_falithrom.value = marcumarField.text;
                        dict.qt_type = "AntiplateletTherapy";
                        antiplateletTherapy.valueChanged(dict);
                    }
                }
            }

        }

    }

}
