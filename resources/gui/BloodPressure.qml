import QtQuick 2.0
import QtQuick.Controls 2.15
import QtQuick.Layouts 2.15

GridLayout {
    property var bloodPressure: {
    }

    rows: 1
    columns: 4
    Layout.fillWidth: true
    Layout.fillHeight: true
    columnSpacing: 15

    TText {
        key: "k_systolic"
        font.bold: true
    }

    Row {
        TextField {
            id: systolicField

            inputMask: "nn9"
            text: bloodPressure.dict.systolic.value.toString()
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

            inputMask: "nn9"
            text: bloodPressure.dict.diastolic.value.toString()
        }

        Text {
            text: "mmHg"
        }

    }

}
