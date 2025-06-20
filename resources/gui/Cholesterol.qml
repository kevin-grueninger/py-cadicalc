import Gui 1.0
import QtQuick 2.15
import QtQuick.Controls 2.15
import QtQuick.Layouts 2.15

ContentRect {
    id: cholesterolComponent

    property var cholesterol
    property alias hdl: hdlField.text
    property alias ldl: ldlField.text
    property alias total: totalField.text

    signal valueChanged(var value)    
    Component.onCompleted: {
        hdlField.textChanged.connect(function() {
            cholesterol.hdl.value = hdlField.text;
            // Ensure the cholesterol object has the correct qt_type
            cholesterol.qt_type = "Cholesterol";
            cholesterolComponent.valueChanged(cholesterol);
        });
        ldlField.textChanged.connect(function() {
            cholesterol.ldl.value = ldlField.text;
            // Ensure the cholesterol object has the correct qt_type
            cholesterol.qt_type = "Cholesterol";
            cholesterolComponent.valueChanged(cholesterol);
        });
        totalField.textChanged.connect(function() {
            cholesterol.total.value = totalField.text;
            // Ensure the cholesterol object has the correct qt_type
            cholesterol.qt_type = "Cholesterol";
            cholesterolComponent.valueChanged(cholesterol);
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

        CTextField {
            id: hdlField

            text: cholesterol.hdl.value
            Layout.fillWidth: true
            Layout.minimumHeight: Style.inputFieldHeight
        }

        TText {
            key: "k_cholesterol_ldl"
            font.bold: true
            color: Style.textColor
            Layout.fillWidth: false
            Layout.preferredWidth: 150
        }

        CTextField {
            id: ldlField

            text: cholesterol.ldl.value
            Layout.fillWidth: true
            Layout.minimumHeight: Style.inputFieldHeight
        }

        TText {
            key: "k_cholesterol_total"
            font.bold: true
            color: Style.textColor
            Layout.fillWidth: false
            Layout.preferredWidth: 150
        }

        CTextField {
            id: totalField

            text: cholesterol.total.value
            Layout.fillWidth: true
            Layout.minimumHeight: Style.inputFieldHeight
        }

    }

}
