import QtQuick 2.0
import QtQuick.Layouts 1.15
import QtQuick.Controls 2.15

GridLayout {

    rows: 1
    columns: 4
    Layout.fillWidth: true
    Layout.fillHeight: true
    columnSpacing: 15

    property var bloodPressure: {}

    Text {
        text: translate.tr("k_systolic")
        font.bold: true
    }

    TextField {
        text: bloodPressure.systolic.value.toString()
    }

    Text {
        text: translate.tr("k_diastolic")
        font.bold: true
    }

    TextField {
        text: bloodPressure.diastolic.value.toString()
    }

}
