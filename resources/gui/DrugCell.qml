import Gui 1.0
import QtQuick 2.15
import QtQuick.Controls 2.15
import QtQuick.Layouts 2.15

ContentRect {
    id: drugCell

    property var drug
    property bool editable: true
    property int columns: 2
    property int rows: 1

    signal valueChanged(var value)

    color: "transparent"
    border.width: 0
    width: parent.width
    implicitHeight: Math.max(mainLayout.implicitHeight, 50)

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

        TextField {
            id: nameField

            objectName: "nameField"
            Layout.fillWidth: true
            Layout.preferredHeight: Style.inputFieldHeight
            text: (drug && drug.name && typeof drug.name.value !== "undefined") ? drug.name.value : translate.tr("k_na")
            enabled: editable
        }

        Connections {
            function onEditingFinished() {
                if (drug.name) {
                    drug.name.value = nameField.text;
                    // Ensure the drug object has the correct qt_type
                    drug.qt_type = "Drug";
                    drugCell.valueChanged(drug);
                }
            }

            target: nameField
        }

        // Dosage
        TText {
            key: "k_dosage"
            font.bold: true
            color: Style.textColor
            Layout.preferredWidth: 40
            Layout.alignment: Qt.AlignVCenter
        }

        TextField {
            id: dosageField

            objectName: "dosageField"
            Layout.fillWidth: true
            Layout.preferredHeight: Style.inputFieldHeight
            text: (drug && drug.dosage && typeof drug.dosage.value !== "undefined") ? String(drug.dosage.value) : translate.tr("k_na")
            enabled: editable
        }

        Connections {
            function onEditingFinished() {
                if (drug.dosage) {
                    drug.dosage.value = dosageField.text;
                    // Ensure the drug object has the correct qt_type
                    drug.qt_type = "Drug";
                    drugCell.valueChanged(drug);
                }
            }

            target: dosageField
        }

        // Producer
        TText {
            key: "k_producer"
            font.bold: true
            color: Style.textColor
            Layout.preferredWidth: 40
            Layout.alignment: Qt.AlignVCenter
        }

        TextField {
            id: producerField

            objectName: "producerField"
            Layout.fillWidth: true
            Layout.preferredHeight: Style.inputFieldHeight
            text: (drug && drug.producer && typeof drug.producer.value !== "undefined") ? drug.producer.value : translate.tr("k_na")
            enabled: editable
        }

        Connections {
            function onEditingFinished() {
                if (drug.producer) {
                    drug.producer.value = producerField.text;
                    // Ensure the drug object has the correct qt_type
                    drug.qt_type = "Drug";
                    drugCell.valueChanged(drug);
                }
            }

            target: producerField
        }

    }

}
