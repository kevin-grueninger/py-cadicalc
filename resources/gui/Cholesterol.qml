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
    Component.onCompleted: {
        hdlField.valueEdited.connect(function(numValue) {
            if (cholesterol) {
                if (typeof cholesterol.hdl !== 'object' || cholesterol.hdl === null)
                    cholesterol.hdl = {
                    "qt_type": "double"
                };
                
                cholesterol.hdl.value = numValue;
                // Ensure the cholesterol object has the correct qt_type
                cholesterol.qt_type = "Cholesterol";
                cholesterolComponent.valueChanged(cholesterol);
            }
        });
        
        ldlField.valueEdited.connect(function(numValue) {
            if (cholesterol) {
                if (typeof cholesterol.ldl !== 'object' || cholesterol.ldl === null)
                    cholesterol.ldl = {
                    "qt_type": "double"
                };
                
                cholesterol.ldl.value = numValue;
                // Ensure the cholesterol object has the correct qt_type
                cholesterol.qt_type = "Cholesterol";
                cholesterolComponent.valueChanged(cholesterol);
            }
        });
        
        totalField.valueEdited.connect(function(numValue) {
            if (cholesterol) {
                if (typeof cholesterol.total !== 'object' || cholesterol.total === null)
                    cholesterol.total = {
                    "qt_type": "double"
                };
                
                cholesterol.total.value = numValue;
                // Ensure the cholesterol object has the correct qt_type
                cholesterol.qt_type = "Cholesterol";
                cholesterolComponent.valueChanged(cholesterol);
            }
        });
    }

    GridLayout {
        id: cholesterolGrid

        anchors.left: parent.left
        anchors.right: parent.right
        anchors.top: parent.top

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

        NumberField {
            id: hdlField

            text: (cholesterol && cholesterol.hdl && typeof cholesterol.hdl.value !== 'undefined' && cholesterol.hdl.value !== null) ? cholesterol.hdl.value : null
            Layout.fillWidth: true
            Layout.minimumHeight: Style.inputFieldHeight
            decimalPlaces: 1
            minValue: 0
            maxValue: 1000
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
        }

    }

}
