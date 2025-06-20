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
                Layout.fillWidth: true
                Layout.minimumHeight: Style.inputFieldHeight
                text: dict.aspirin_plus_dual_antiplatelet.value
                onTextChanged: {
                    dict.aspirin_plus_dual_antiplatelet.value = text;
                    // Ensure the dict has the correct qt_type
                    dict.qt_type = "AntiplateletTherapy";
                    antiplateletTherapy.valueChanged(dict);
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
                Layout.fillWidth: true
                Layout.minimumHeight: Style.inputFieldHeight
                text: dict.aspirin_plus_low_dose_doac.value
                onTextChanged: {
                    dict.aspirin_plus_low_dose_doac.value = text;
                    // Ensure the dict has the correct qt_type
                    dict.qt_type = "AntiplateletTherapy";
                    antiplateletTherapy.valueChanged(dict);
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
                Layout.fillWidth: true
                Layout.minimumHeight: Style.inputFieldHeight
                text: dict.aspirin.value
                onTextChanged: {
                    dict.aspirin.value = text;
                    // Ensure the dict has the correct qt_type
                    dict.qt_type = "AntiplateletTherapy";
                    antiplateletTherapy.valueChanged(dict);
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
                Layout.fillWidth: true
                Layout.minimumHeight: Style.inputFieldHeight
                text: dict.marcumar_falithrom.value
                readOnly: !editable
                onTextChanged: {
                    dict.marcumar_falithrom.value = text;
                    // Ensure the dict has the correct qt_type
                    dict.qt_type = "AntiplateletTherapy";
                    antiplateletTherapy.valueChanged(dict);
                }
            }

        }

    }

}
