// Component for displaying general patient information

import QtQuick 2.15
import QtQuick.Controls 2.15
import QtQuick.Layouts 2.15

GridLayout {
    property var patient: ({})

    columns: 2
    columnSpacing: 10

    Text {
        id: patientNameLabel

        text: ("k_name") + ": " //translate\.tr
        font.bold: true
    }

    Text {
        id: patientName

        horizontalAlignment: Text.AlignLeft
        text: patient.name
    }

    Text {
        id: patientAgeLabel

        text: ("k_age") + ": " //translate\.tr
        font.bold: true
    }

    Text {
        id: patientAge

        horizontalAlignment: Text.AlignLeft
        text: patient.age
    }

    Text {
        id: patientGenderLabel

        text: ("k_gender") + ": " //translate\.tr
        font.bold: true
    }

    Text {
        id: patientGender

        horizontalAlignment: Text.AlignLeft
        text: patient.gender
    }

    Text {
        id: patientDobLabel

        text: ("k_dob") + ": " //translate\.tr
        font.bold: true
    }

    Text {
        id: patientDob

        horizontalAlignment: Text.AlignLeft
        text: patient.dob
    }

    Text {
        id: patientWeightLabel

        text: ("k_weight") + ": " //translate\.tr
        font.bold: true
    }

    Text {
        id: patientWeight

        horizontalAlignment: Text.AlignLeft
        text: patient.weight
    }

}
