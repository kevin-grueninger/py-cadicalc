import QtQuick 2.15
import QtQuick.Controls 2.15
import QtQuick.Layouts 2.15

Rectangle {
    id: rectangle

    property var diuretics
    property bool editable

    signal valueChanged(var value)

    color: "#ffffff"
    anchors.fill: parent

    ColumnLayout {
        RowLayout {
            TText {
                key: "k_loop_diuretics"
                font.bold: true
            }

            Boolean {
                booleanValue: diuretics.loop_diuretics
                editable: editable
                Component.onCompleted: {
                    onValueChanged.connect(function() {
                        diuretics.loop_diuretics = booleanValue;
                        rectangle.valueChanged(diuretics); // Emit the parent's valueChanged signal
                    });
                }
            }

        }

        TText {
            key: "k_torasemide"
            font.bold: true
        }

        DrugCell {
            drug: diuretics.torasemide
            editable: editable
            rows: 1
            columns: 6
            Component.onCompleted: {
                onValueChanged.connect(function() {
                    rectangle.valueChanged(diuretics); // Emit the parent's valueChanged signal
                });
            }
        }

        TText {
            key: "k_furosemide"
            font.bold: true
        }

        DrugCell {
            drug: diuretics.furosemide
            editable: editable
            rows: 1
            columns: 6
            Component.onCompleted: {
                onValueChanged.connect(function() {
                    rectangle.valueChanged(diuretics); // Emit the parent's valueChanged signal
                });
            }
        }

        TText {
            key: "k_thiazide_diuretics"
            font.bold: true
        }

        DrugCell {
            drug: diuretics.thiazide_diuretics
            editable: editable
            rows: 1
            columns: 6
            Component.onCompleted: {
                onValueChanged.connect(function() {
                    rectangle.valueChanged(diuretics); // Emit the parent's valueChanged signal
                });
            }
        }

    }

}
