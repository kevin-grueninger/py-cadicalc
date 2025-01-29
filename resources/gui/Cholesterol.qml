import QtQuick 2.15
import QtQuick.Controls 2.15
import QtQuick.Layouts 2.15

Item {

    property var cholesterol
    Layout.fillWidth: true
    ColumnLayout {
        Layout.fillWidth: true
        RowLayout {
            Layout.fillWidth: true

            Text {
                text: translate.tr("k_cholesterol_hdl")
                font.bold: true
            }
            TextField {
                text: cholesterol.hdl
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
                text: cholesterol.ldl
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
                text: cholesterol.total
                Layout.fillWidth: true
            }
        }
    }
    Component.onCompleted: {
        tableRow.height = 50
    }
}
