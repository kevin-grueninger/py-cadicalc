import QtQuick 2.15
import QtQuick.Controls 2.15
import QtQuick.Layouts 2.15

Item {
    id: _item
    property var diuretics
    property bool editable

    Rectangle {
        id: rectangle
        color: "#ffffff"
        anchors.fill: parent

        GridLayout {
            x: 100
            anchors.left: parent.left
            anchors.right: parent.right
            anchors.top: parent.top
            anchors.bottom: parent.bottom
            anchors.rightMargin: parent.width / 2
            antialiasing: false
            rowSpacing: 0
            columnSpacing: 0
            rows: 4
            columns: 2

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

}
