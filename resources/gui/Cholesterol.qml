import "." as Gui
import "./Base" as Base
import QtQuick 2.15
import QtQuick.Controls 2.15
import QtQuick.Layouts 2.15

Rectangle {
    id: rectangle

    property var cholesterol
    property alias hdl: hdl.text
    property alias ldl: ldl.text
    property alias total: total.text

    signal valueChanged(var value)

    color: Style.backgroundColor
    anchors.fill: parent
    Component.onCompleted: {
        hdl.textChanged.connect(function() {
            cholesterol.hdl.value = hdl.text;
            valueChanged(cholesterol);
        });
        ldl.textChanged.connect(function() {
            cholesterol.ldl.value = ldl.text;
            valueChanged(cholesterol);
        });
        total.textChanged.connect(function() {
            cholesterol.total.value = total.text;
            valueChanged(cholesterol);
        });
    }

    ColumnLayout {
        spacing: Style.defaultMargin
        anchors.fill: parent
        anchors.margins: Style.defaultPadding

        Rectangle {
            color: Style.panel.backgroundColor
            border.color: Style.panel.borderColor
            border.width: Style.panel.borderWidth
            radius: Style.panel.borderRadius
            Layout.fillWidth: true
            Layout.preferredHeight: cholesterolGrid.implicitHeight + Style.defaultMargin

            GridLayout {
                id: cholesterolGrid

                anchors.fill: parent
                anchors.margins: Style.defaultPadding
                columns: 2
                rowSpacing: Style.smallMargin
                columnSpacing: Style.defaultMargin

                TText {
                    key: "k_cholesterol_hdl"
                    font.bold: true
                    color: Style.textColor
                    Layout.fillWidth: false
                    Layout.preferredWidth: 150
                }

                Base.TextField {
                    id: hdl

                    text: cholesterol.hdl.value
                    Layout.fillWidth: true
                }

                TText {
                    key: "k_cholesterol_ldl"
                    font.bold: true
                    color: Style.textColor
                    Layout.fillWidth: false
                    Layout.preferredWidth: 150
                }

                Base.TextField {
                    id: ldl

                    text: cholesterol.ldl.value
                    Layout.fillWidth: true
                }

                TText {
                    key: "k_cholesterol_total"
                    font.bold: true
                    color: Style.textColor
                    Layout.fillWidth: false
                    Layout.preferredWidth: 150
                }

                Base.TextField {
                    id: total

                    text: cholesterol.total.value
                    Layout.fillWidth: true
                }

            }

        }

    }

}
