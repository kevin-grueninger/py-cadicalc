import QtQuick 2.15
import QtQuick.Controls 2.15
import QtQuick.Layouts 2.15

Item {
    property var diuretics
    property bool editable

    GridLayout {
        columns: 2
        rowSpacing: 15
        
        // anchors.fill: parent
        
        Text {
            text: "Loop Diuretics"
            font.bold: true
        }

        CheckBox {
            checked: diuretics.loop_diuretics
            enabled: editable
            onCheckedChanged: {
                diuretics.loop_diuretics = checked;
            }
        }

        Text {
            text: "Torasemide"
            font.bold: true
        }

        DrugCell {
            drug: diuretics.torasemide
            editable: editable
            rows: 1
            columns: 6
        }

        Text {
            text: "Furosemide"
            font.bold: true
        }

        DrugCell {
            drug: diuretics.furosemide
            editable: editable
            rows: 1
            columns: 6
        }

        Text {
            text: "Thiazide Diuretics"
            font.bold: true
        }

        DrugCell {
            drug: diuretics.thiazide_diuretics
            editable: editable
            rows: 1
            columns: 6
        }

    }

}
