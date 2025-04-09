import QtQuick 2.15
import QtQuick.Controls 2.15
import QtQuick.Layouts 2.15
import Cadicalc 1.0

Grid {
    id: antiplateletTherapy
    
    property var dict
    property bool editable: true
    
    columns: 2
    Layout.fillWidth: true
    Layout.fillHeight: true
    spacing: 5
    
    Text {
        text: translate.phrase("k_p_aspirin_dual_antiplatelet")
        font.bold: true
    }

    TextField {
        Layout.fillWidth: true
        text: dict.aspirin_plus_dual_antiplatelet.value
        readOnly: !editable
    }

    Text {
        text: translate.phrase("k_p_aspirin_low_dose_doac")
        font.bold: true
    }

    TextField {
        Layout.fillWidth: true
        text: dict.aspirin_plus_low_dose_doac.value
        readOnly: !editable
    }

    Text {
        text: translate.phrase("k_p_aspirin")
        font.bold: true
    }

    TextField {
        Layout.fillWidth: true
        text: dict.aspirin.value
        readOnly: !editable
    }

    Text {
        text: translate.phrase("k_p_marcumar_falithrom")
        font.bold: true
    }

    TextField {
        Layout.fillWidth: true
        text: dict.marcumar_falithrom.value
        readOnly: !editable
    }
}
