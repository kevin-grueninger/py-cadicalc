import QtQuick 2.15
import QtQuick.Controls 2.15
import QtQuick.Layouts 2.15
import "." as Gui

Rectangle {
    id: rectangle

    property var diuretics
    property bool editable

    signal valueChanged(var value)

    color: Style.backgroundColor
    ColumnLayout {
        spacing: Style.defaultMargin
        anchors.fill: parent
        anchors.margins: Style.defaultPadding

        // Outer rounded rectangle container with gray background
        Rectangle {
            color: Style.panel.backgroundColor
            border.color: Style.panel.borderColor
            border.width: Style.panel.borderWidth
            radius: Style.panel.borderRadius
            Layout.fillWidth: true
            Layout.preferredHeight: innerLayout.implicitHeight + Style.defaultMargin
              ColumnLayout {
                id: innerLayout
                anchors.fill: parent
                anchors.margins: Style.defaultPadding
                spacing: Style.defaultMargin
                
                // Loop Diuretics switch
                GridLayout {
                    columns: 2
                    Layout.fillWidth: true
                    columnSpacing: Style.smallMargin
                    
                    TText {
                        key: "k_loop_diuretics"
                        font.bold: true
                        color: Style.textColor
                        Layout.fillWidth: false
                        Layout.preferredWidth: 125
                    }
                    
                    Boolean {
                        booleanValue: diuretics.loop_diuretics
                        Layout.fillWidth: true
                        Layout.preferredHeight: 50
                        Component.onCompleted: {
                            onValueChanged.connect(function() {
                                diuretics.loop_diuretics = booleanValue;
                                rectangle.valueChanged(diuretics);
                            });
                        }
                    }
                }

                // Torasemide group
                GridLayout {
                    columns: 2
                    Layout.fillWidth: true
                    columnSpacing: 8
                    
                    TText {
                        key: "k_torasemide"
                        font.bold: true
                        Layout.fillWidth: false
                        Layout.preferredWidth: 125
                    }
                    
                    Rectangle {
                        color: "#ffffff"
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
                            anchors.margins: 4
                            Component.onCompleted: {
                                onValueChanged.connect(function() {
                                    rectangle.valueChanged(diuretics);
                                });
                            }
                        }
                    }
                }

                // Furosemide group
                GridLayout {
                    columns: 2
                    Layout.fillWidth: true
                    columnSpacing: 8
                    
                    TText {
                        key: "k_furosemide"
                        font.bold: true
                        Layout.fillWidth: false
                        Layout.preferredWidth: 125
                    }
                    
                    Rectangle {
                        color: "#ffffff"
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
                            anchors.margins: 4
                            Component.onCompleted: {
                                onValueChanged.connect(function() {
                                    rectangle.valueChanged(diuretics);
                                });
                            }
                        }
                    }
                }

                // Thiazide Diuretics group
                GridLayout {
                    columns: 2
                    Layout.fillWidth: true
                    columnSpacing: 8
                    
                    TText {
                        key: "k_thiazide_diuretics"
                        font.bold: true
                        Layout.fillWidth: false
                        Layout.preferredWidth: 125
                    }
                    
                    Rectangle {
                        color: "#ffffff"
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
                            anchors.margins: 4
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
    }
}
