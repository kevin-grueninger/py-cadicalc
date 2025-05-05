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
        spacing: 16
        anchors.fill: parent
        anchors.margins: 8

        // Loop Diuretics switch
        RowLayout {
            spacing: 12
            Layout.fillWidth: true
            Layout.leftMargin: 8

            TText {
                key: "k_loop_diuretics"
                font.bold: true
            }

            Boolean {
                booleanValue: diuretics.loop_diuretics
                editable: editable
                Layout.preferredWidth: 120
                Component.onCompleted: {
                    onValueChanged.connect(function() {
                        diuretics.loop_diuretics = booleanValue;
                        rectangle.valueChanged(diuretics);
                    });
                }
            }
        }

        // Torasemide group
        ColumnLayout {
            spacing: 4
            Layout.fillWidth: true

            TText {
                key: "k_torasemide"
                font.bold: true
                Layout.leftMargin: 8
            }

            Rectangle {
                color: "#f5f5f5"
                border.color: "#cccccc"
                border.width: 1
                radius: 4
                Layout.fillWidth: true
                Layout.preferredHeight: 50
                
                DrugCell {
                    drug: diuretics.torasemide
                    editable: editable
                    rows: 1
                    columns: 6
                    anchors.fill: parent
                    anchors.margins: 8
                    Component.onCompleted: {
                        onValueChanged.connect(function() {
                            rectangle.valueChanged(diuretics);
                        });
                    }
                }
            }
        }

        // Furosemide group
        ColumnLayout {
            spacing: 4
            Layout.fillWidth: true

            TText {
                key: "k_furosemide"
                font.bold: true
                Layout.leftMargin: 8
            }

            Rectangle {
                color: "#f5f5f5"
                border.color: "#cccccc"
                border.width: 1
                radius: 4
                Layout.fillWidth: true
                Layout.preferredHeight: 50
                
                DrugCell {
                    drug: diuretics.furosemide
                    editable: editable
                    rows: 1
                    columns: 6
                    anchors.fill: parent
                    anchors.margins: 8
                    Component.onCompleted: {
                        onValueChanged.connect(function() {
                            rectangle.valueChanged(diuretics);
                        });
                    }
                }
            }
        }

        // Thiazide Diuretics group
        ColumnLayout {
            spacing: 4
            Layout.fillWidth: true

            TText {
                key: "k_thiazide_diuretics"
                font.bold: true
                Layout.leftMargin: 8
            }

            Rectangle {
                color: "#f5f5f5"
                border.color: "#cccccc" 
                border.width: 1
                radius: 4
                Layout.fillWidth: true
                Layout.preferredHeight: 50
                
                DrugCell {
                    drug: diuretics.thiazide_diuretics
                    editable: editable
                    rows: 1
                    columns: 6
                    anchors.fill: parent
                    anchors.margins: 8
                    Component.onCompleted: {
                        onValueChanged.connect(function() {
                            rectangle.valueChanged(diuretics);
                        });
                    }
                }
            }
        }
    }
}
