import QtQuick 2.15
import QtQuick.Controls 2.15
import QtQuick.Layouts 2.15

Rectangle {
    id: drugCell

    property var drug
    property bool editable: false
    property int columns: parent.height < 300 ? 2 : 6
    property int rows: parent.height < 300 ? 1 : 3

    border.color: "#000000"
    border.width: 5
    width: 640

    signal valueChanged(var value)

    Pane {
        id: pane

        anchors.fill: parent

        GridLayout {
            id: columnLayout

            anchors.fill: parent
            anchors.leftMargin: 0
            anchors.rightMargin: 0
            anchors.topMargin: 0
            anchors.bottomMargin: 0
            rowSpacing: 5
            columns: drugCell.columns
            rows: drugCell.rows

            TText {
                key: "k_name"
                font.bold: true
                elide: Text.ElideRight
            }

            TextField {
                text: drug.name ? drug.name.value : translate.tr("k_na")
                readOnly: !editable
            }

            TText {
                key: "k_dosage"
                font.bold: true
                elide: Text.ElideRight
            }

            TextField {
                text: drug.dosage ? drug.dosage.value.toString() : translate.tr("k_na")
                readOnly: !editable
            }

            TText {
                key: "k_producer"
                font.bold: true
                elide: Text.ElideRight
            }

            TextField {
                text: drug.producer ? drug.producer.value : translate.tr("k_na")
                readOnly: !editable
            }

        }

    }

}
