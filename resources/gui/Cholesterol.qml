import QtQuick 2.15
import QtQuick.Controls 2.15
import QtQuick.Layouts 2.15

Item {
    property var cholesterol
    property alias hdl: hdl.text
    property alias ldl: ldl.text
    property alias total: total.text

    signal valueChanged(var value)

    Layout.fillWidth: true
    Component.onCompleted: {
        tableRow.height = 50;
        hdl.onTextChanged.connect(function() {
            cholesterol.hdl.value = hdl.text;
            valueChanged(cholesterol);
        });
        ldl.onTextChanged.connect(function() {
            cholesterol.ldl.value = ldl.text;
            valueChanged(cholesterol);
        });
        total.onTextChanged.connect(function() {
            cholesterol.total.value = total.text;
            valueChanged(cholesterol);
        });
    }

    ColumnLayout {
        Layout.fillWidth: true

        RowLayout {
            Layout.fillWidth: true

            TText {
                key: "k_cholesterol_hdl"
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

            TText {
                key: "k_cholesterol_ldl"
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

            TText {
                key: "k_cholesterol_total"
                font.bold: true
            }

            TextField {
                id: total

                text: cholesterol.total.value
                Layout.fillWidth: true
            }

        }

    }

}
