import "." as Gui
import "./Base" as Base
import QtQuick 2.15
import QtQuick.Controls 2.15
import QtQuick.Layouts 2.15

Rectangle {
    id: drugCell

    property var drug
    property bool editable: false
    property int columns: 2
    property int rows: 1

    signal valueChanged(var value)

    color: "transparent"
    border.width: 0
    width: parent.width
    height: parent.height

    GridLayout {
        id: mainLayout

        anchors.fill: parent
        columns: 6
        rowSpacing: Style.smallMargin
        columnSpacing: Style.defaultMargin // Name

        TText {
            key: "k_name"
            font.bold: true
            color: Style.textColor
            Layout.preferredWidth: 40
            Layout.alignment: Qt.AlignVCenter
        }

        Base.TextField {
            id: nameField

            Layout.fillWidth: true
            Layout.preferredHeight: Style.inputFieldHeight
            text: drug.name ? drug.name.value : translate.tr("k_na")
            readOnly: !editable
            onEditingFinished: {
                if (drug.name) {
                    drug.name.value = text;
                    drugCell.valueChanged(drug);
                }
            }
        }

        // Dosage
        TText {
            key: "k_dosage"
            font.bold: true
            color: Style.textColor
            Layout.preferredWidth: 40
            Layout.alignment: Qt.AlignVCenter
        }

        Base.TextField {
            id: dosageField

            Layout.fillWidth: true
            Layout.preferredHeight: Style.inputFieldHeight
            text: drug.dosage ? drug.dosage.value.toString() : translate.tr("k_na")
            readOnly: !editable
            onEditingFinished: {
                if (drug.dosage) {
                    drug.dosage.value = text;
                    drugCell.valueChanged(drug);
                }
            }
        }

        // Producer
        TText {
            key: "k_producer"
            font.bold: true
            color: Style.textColor
            Layout.preferredWidth: 40
            Layout.alignment: Qt.AlignVCenter
        }

        Base.TextField {
            id: producerField

            Layout.fillWidth: true
            Layout.preferredHeight: Style.inputFieldHeight
            text: drug.producer ? drug.producer.value : translate.tr("k_na")
            readOnly: !editable
            onEditingFinished: {
                if (drug.producer) {
                    drug.producer.value = text;
                    drugCell.valueChanged(drug);
                }
            }
        }

    }

}
