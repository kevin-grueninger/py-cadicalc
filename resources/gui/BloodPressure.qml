import QtQuick 2.0
import QtQuick.Controls 2.15
import QtQuick.Layouts 2.15

GridLayout {
    property var bloodPressure: {
    }

    signal valueChanged(var value)

    rows: 1
    columns: 4
    Layout.fillWidth: true
    Layout.fillHeight: true
    columnSpacing: 15
    Component.onCompleted: {
        systolicField.textChanged.connect(function() {
            bloodPressure.dict.systolic.value = parseInt(systolicField.text);
            valueChanged(bloodPressure);
        });
        diastolicField.textChanged.connect(function() {
            bloodPressure.dict.diastolic.value = parseInt(diastolicField.text);
            valueChanged(bloodPressure);
        });
    }

    TText {
        key: "k_systolic"
        font.bold: true
    }

    Row {
        TextField {
            id: systolicField

            text: bloodPressure.dict.systolic.value.toString()

            validator: IntValidator {
                bottom: 0
            }

        }

        Text {
            text: "mmHg"
        }

    }

    TText {
        key: "k_diastolic"
        font.bold: true
    }

    Row {
        spacing: 1

        TextField {
            id: diastolicField

            text: bloodPressure.dict.diastolic.value.toString()

            validator: IntValidator {
                bottom: 0
            }

        }

        Text {
            text: "mmHg"
        }

    }

}
