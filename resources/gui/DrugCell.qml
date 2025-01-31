import QtQuick 2.15
import QtQuick.Controls 2.15
import QtQuick.Layouts 2.15

Rectangle {
    id: drugCell

    property var drug: {}
    property bool editable: false

    border.color: "#000000"
    border.width: 1
    
    property int columns:  parent.height < 300 ? 2 : 6
    property int rows: parent.height < 300 ? 1 : 3


    GridLayout {
        id: columnLayout

        anchors.fill: parent
        rowSpacing: 5
        columns: drugCell.columns
        rows: drugCell.rows

        Text {
            text: "Name"
            font.bold: true
            elide: Text.ElideRight
        }

        TextField {
            text: drug.name ? drug.name.value : translate.tr("k_na")
            readOnly: !editable
        }

        Text {
            text: "Dosage"
            font.bold: true
            elide: Text.ElideRight
        }

        TextField {
            text: drug.dosage ? drug.dosage.value.toString() : translate.tr("k_na")
            readOnly: !editable
        }

        Text {
            text: "Producer"
            font.bold: true
            elide: Text.ElideRight
        }

        TextField {
            text: drug.producer ? drug.producer.value : translate.tr("k_na")
            readOnly: !editable
        }

    }

}
