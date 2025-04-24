// Component for displaying general patient information

import QtQuick 2.15
import QtQuick.Controls 2.15
import QtQuick.Layouts 2.15

GridLayout {
    property var patient: ({
    })

    Layout.alignment: Qt.AlignLeft
    columns: 2
    columnSpacing: 10
    rowSpacing: 10
    Layout.fillHeight: true
    width: implicitWidth

    TText {
        id: patientNameLabel

        key: "k_name"
        font.bold: true
        Layout.preferredHeight: implicitHeight
        horizontalAlignment: Text.AlignLeft
        Layout.alignment: Qt.AlignLeft
    }

    Text {
        id: patientName

        horizontalAlignment: Text.AlignLeft
        text: patient.name
        Layout.preferredHeight: implicitHeight
        Layout.alignment: Qt.AlignLeft
    }

    TText {
        id: patientAgeLabel

        key: "k_age"
        font.bold: true
        horizontalAlignment: Text.AlignLeft
        Layout.preferredHeight: implicitHeight
        Layout.alignment: Qt.AlignLeft
    }

    Text {
        id: patientAge

        horizontalAlignment: Text.AlignLeft
        text: patient.age
        Layout.preferredHeight: implicitHeight
        Layout.alignment: Qt.AlignLeft
    }

    TText {
        id: patientGenderLabel

        key: "k_gender"
        font.bold: true
        Layout.preferredHeight: implicitHeight
        Layout.alignment: Qt.AlignLeft
    }

    Text {
        id: patientGender

        horizontalAlignment: Text.AlignLeft
        text: patient.gender
        Layout.preferredHeight: implicitHeight
        Layout.alignment: Qt.AlignLeft
    }

    TText {
        id: patientDobLabel

        key: "k_dob"
        font.bold: true
        horizontalAlignment: Text.AlignLeft
        Layout.preferredHeight: implicitHeight
        Layout.alignment: Qt.AlignLeft
    }

    Text {
        id: patientDob

        horizontalAlignment: Text.AlignLeft
        text: patient.dob
        Layout.preferredHeight: implicitHeight
        Layout.alignment: Qt.AlignLeft
    }

    TText {
        id: patientWeightLabel

        key: "k_weight"
        font.bold: true
        horizontalAlignment: Text.AlignLeft
        Layout.preferredHeight: implicitHeight
        Layout.alignment: Qt.AlignLeft
    }

    Text {
        id: patientWeight

        horizontalAlignment: Text.AlignLeft
        text: patient.weight
        Layout.preferredHeight: implicitHeight
        Layout.alignment: Qt.AlignLeft
    }

}
