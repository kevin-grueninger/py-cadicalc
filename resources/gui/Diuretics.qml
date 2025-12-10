import Gui 1.0
import QtQuick 2.15
import QtQuick.Controls 2.15
import QtQuick.Layouts 2.15

ContentRect {
    id: rectangle

    property var diuretics
    property bool editable

    signal valueChanged(var value)

    ColumnLayout {
        id: innerLayout

        spacing: Style.defaultMargin
        anchors.left: parent.left
        anchors.right: parent.right
        anchors.top: parent.top

        RowLayout {
            Layout.fillWidth: true

            TText {
                key: "k_loop_diuretics"
                font.bold: true
                color: Style.textColor
                Layout.preferredWidth: 125
            }

            Boolean {
                id: loopDiureticsBool

                fillParentWidth: false
                booleanValue: diuretics.loop_diuretics // Sets initial state
                onValueChanged: function(value) {
                    // CORRECTED: Formal parameter
                    diuretics.loop_diuretics = value;
                    // Ensure the diuretics object has the correct qt_type
                    diuretics.qt_type = "Diuretics";
                    rectangle.valueChanged(diuretics);
                }
            }

        }

        RowLayout {
            Layout.fillWidth: true

            TText {
                key: "k_torasemide"
                font.bold: true
                Layout.preferredWidth: 125
            }

            DrugCell {
                id: torasemideDrugCell

                fillParentWidth: false
                drug: diuretics.torasemide
                editable: editable
                dosageUnit: "mg/d"
                rows: 1
                columns: 6
                onValueChanged: function(updatedDrug) {
                    diuretics.torasemide = updatedDrug;
                    // Ensure the diuretics object has the correct qt_type
                    diuretics.qt_type = "Diuretics";
                    rectangle.valueChanged(diuretics);
                }
            }

        }

        RowLayout {
            Layout.fillWidth: true

            TText {
                key: "k_furosemide"
                font.bold: true
                Layout.fillWidth: false
                Layout.preferredWidth: 125
            }

            DrugCell {
                id: furosemideDrugCell

                fillParentWidth: false
                drug: diuretics.furosemide
                editable: editable
                dosageUnit: "mg/d"
                rows: 1
                columns: 6
                onValueChanged: function(updatedDrug) {
                    diuretics.furosemide = updatedDrug;
                    // Ensure the diuretics object has the correct qt_type
                    diuretics.qt_type = "Diuretics";
                    rectangle.valueChanged(diuretics);
                }
            }

        }

        RowLayout {
            Layout.fillWidth: true

            TText {
                key: "k_thiazide_diuretics"
                font.bold: true
                Layout.preferredWidth: 125
            }

            DrugCell {
                id: thiazideDrugCell

                fillParentWidth: false
                drug: diuretics.thiazide_diuretics
                editable: editable
                dosageUnit: "mg/d"
                rows: 1
                columns: 6
                onValueChanged: function(updatedDrug) {
                    diuretics.thiazide_diuretics = updatedDrug;
                    // Ensure the diuretics object has the correct qt_type
                    diuretics.qt_type = "Diuretics";
                    rectangle.valueChanged(diuretics);
                }
            }

        }

    }

}
