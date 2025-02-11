import QtQuick 2.15
import QtQuick.Controls 2.15
import QtQuick.Layouts 1.15

Item {
    property var cholesterol
    property alias hdl: hdl.text
    property alias ldl: ldl.text
    property alias total: total.text

    signal onValueChanged()

    Layout.fillWidth: true
    Component.onCompleted: {
        tableRow.height = 50;
    }


    ColumnLayout {
        Layout.fillWidth: true

        RowLayout {
            Layout.fillWidth: true

            Text {
                text: translate.tr("k_cholesterol_hdl")
                font.bold: true
            }

            TextField {
                id: hdl

                text: cholesterol.hdl.value
                Layout.fillWidth: true
            }

        }

        RowLayout {
            Layout.fillWidth: true

            Text {
                text: translate.tr("k_cholesterol_ldl")
                font.bold: true
            }

            TextField {
                id: ldl

                text: cholesterol.ldl.value
                Layout.fillWidth: true
            }

        }

        RowLayout {
            Layout.fillWidth: true

            Text {
                text: translate.tr("k_cholesterol_total")
                font.bold: true
            }

            TextField {
                id: total

                text: cholesterol.total.value
                Layout.fillWidth: true
                onTextChanged: {
                    onValueChanged();
                }
            }

        }

    }

}
