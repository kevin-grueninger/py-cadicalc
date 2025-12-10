import Gui 1.0
import QtQuick 2.15
import QtQuick.Controls 2.15
import QtQuick.Layouts 2.15
import "Base"

ContentRect {
    id: cholesterolComponent

    property var cholesterol
    property alias hdl: hdlField.text
    property alias ldl: ldlField.text
    property alias total: totalField.text

    signal valueChanged(var value)

    GridLayout {
        id: cholesterolGrid

        anchors.left: parent.left
        anchors.right: parent.right
        anchors.top: parent.top

        columns: 3
        rowSpacing: Style.smallMargin
        columnSpacing: Style.defaultMargin

        TText {
            key: "k_cholesterol_hdl"
            font.bold: true
            color: Style.textColor
            Layout.fillWidth: false
            Layout.preferredWidth: 150
        }

        NumberField {
            id: hdlField

            text: (cholesterol && cholesterol.hdl && typeof cholesterol.hdl.value !== 'undefined' && cholesterol.hdl.value !== null) ? cholesterol.hdl.value : null
            Layout.fillWidth: true
            Layout.minimumHeight: Style.inputFieldHeight
            decimalPlaces: 1
            minValue: 0
            maxValue: 1000
            onValueEdited: function(numValue) {
                if (cholesterol) {
                    if (typeof cholesterol.dict !== 'object' || cholesterol.dict === null)
                        cholesterol.dict = {};
                    if (typeof cholesterol.dict.hdl !== 'object' || cholesterol.dict.hdl === null)
                        cholesterol.dict.hdl = {"qt_type": "double"};
                    cholesterol.dict.hdl.value = numValue;
                    cholesterol.qt_type = "Cholesterol";
                    cholesterolComponent.valueChanged(cholesterol);
                }
            }
        }

        Text {
            text: "mg/dL"
            color: Style.textColor
            font.pixelSize: Style.defaultFontSize
            Layout.preferredWidth: 45
            Layout.alignment: Qt.AlignVCenter
        }

        TText {
            key: "k_cholesterol_ldl"
            font.bold: true
            color: Style.textColor
            Layout.fillWidth: false
            Layout.preferredWidth: 150
        }

        NumberField {
            id: ldlField

            text: (cholesterol && cholesterol.ldl && typeof cholesterol.ldl.value !== 'undefined' && cholesterol.ldl.value !== null) ? cholesterol.ldl.value : null
            Layout.fillWidth: true
            Layout.minimumHeight: Style.inputFieldHeight
            decimalPlaces: 1
            minValue: 0
            maxValue: 1000
            onValueEdited: function(numValue) {
                if (cholesterol) {
                    if (typeof cholesterol.dict !== 'object' || cholesterol.dict === null)
                        cholesterol.dict = {};
                    if (typeof cholesterol.dict.ldl !== 'object' || cholesterol.dict.ldl === null)
                        cholesterol.dict.ldl = {"qt_type": "double"};
                    cholesterol.dict.ldl.value = numValue;
                    cholesterol.qt_type = "Cholesterol";
                    cholesterolComponent.valueChanged(cholesterol);
                }
            }
        }

        Text {
            text: "mg/dL"
            color: Style.textColor
            font.pixelSize: Style.defaultFontSize
            Layout.preferredWidth: 45
            Layout.alignment: Qt.AlignVCenter
        }

        TText {
            key: "k_cholesterol_total"
            font.bold: true
            color: Style.textColor
            Layout.fillWidth: false
            Layout.preferredWidth: 150
        }

        NumberField {
            id: totalField

            text: (cholesterol && cholesterol.total && typeof cholesterol.total.value !== 'undefined' && cholesterol.total.value !== null) ? cholesterol.total.value : null
            Layout.fillWidth: true
            Layout.minimumHeight: Style.inputFieldHeight
            decimalPlaces: 1
            minValue: 0
            maxValue: 1000
            onValueEdited: function(numValue) {
                if (cholesterol) {
                    if (typeof cholesterol.dict !== 'object' || cholesterol.dict === null)
                        cholesterol.dict = {};
                    if (typeof cholesterol.dict.total !== 'object' || cholesterol.dict.total === null)
                        cholesterol.dict.total = {"qt_type": "double"};
                    cholesterol.dict.total.value = numValue;
                    cholesterol.qt_type = "Cholesterol";
                    cholesterolComponent.valueChanged(cholesterol);
                }
            }
        }

        Text {
            text: "mg/dL"
            color: Style.textColor
            font.pixelSize: Style.defaultFontSize
            Layout.preferredWidth: 45
            Layout.alignment: Qt.AlignVCenter
        }

    }

}
