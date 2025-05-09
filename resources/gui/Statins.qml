import QtQuick 2.15
import QtQuick.Controls 2.15
import QtQuick.Layouts 2.15
import "." as Gui

Rectangle {
    id: rectangle

    property var statins

    signal valueChanged(var value)

    color: Style.backgroundColor
    ColumnLayout {
        id: columnLayout

        spacing: Style.defaultMargin
        anchors.fill: parent
        anchors.margins: Style.defaultPadding

        Rectangle {
            color: Style.panel.backgroundColor
            border.color: Style.panel.borderColor
            border.width: Style.panel.borderWidth
            radius: Style.panel.borderRadius
            Layout.fillWidth: true
            Layout.preferredHeight: statinsGrid.implicitHeight + Style.defaultMargin

            GridLayout {
                id: statinsGrid

                anchors.fill: parent
                anchors.margins: 8
                columns: 2
                rowSpacing: 4
                columnSpacing: 8

                // Atorvastatin
                TText {
                    key: "k_statins_atorvastatin"
                    font.bold: true
                    Layout.fillWidth: false
                    Layout.preferredWidth: 150
                }

                Boolean {
                    booleanValue: statins.atorvastatin
                    Layout.fillWidth: true
                    Layout.preferredHeight: 50
                    Component.onCompleted: {
                        onValueChanged.connect(function() {
                            statins.atorvastatin = booleanValue;
                            rectangle.valueChanged(statins);
                        });
                    }
                }

                // Fluvastatin
                TText {
                    key: "k_statins_fluvastatin"
                    font.bold: true
                    Layout.fillWidth: false
                    Layout.preferredWidth: 150
                }

                Boolean {
                    booleanValue: statins.fluvastatin
                    Layout.fillWidth: true
                    Layout.preferredHeight: 50
                    Component.onCompleted: {
                        onValueChanged.connect(function() {
                            statins.fluvastatin = booleanValue;
                            rectangle.valueChanged(statins);
                        });
                    }
                }

                // Lovastatin
                TText {
                    key: "k_statins_lovastatin"
                    font.bold: true
                    Layout.fillWidth: false
                    Layout.preferredWidth: 150
                }

                Boolean {
                    booleanValue: statins.lovastatin
                    Layout.fillWidth: true
                    Layout.preferredHeight: 50
                    Component.onCompleted: {
                        onValueChanged.connect(function() {
                            statins.lovastatin = booleanValue;
                            rectangle.valueChanged(statins);
                        });
                    }
                }

                // Pravastatin
                TText {
                    key: "k_statins_pravastatin"
                    font.bold: true
                    Layout.fillWidth: false
                    Layout.preferredWidth: 150
                }

                Boolean {
                    booleanValue: statins.pravastatin
                    Layout.fillWidth: true
                    Layout.preferredHeight: 50
                    Component.onCompleted: {
                        onValueChanged.connect(function() {
                            statins.pravastatin = booleanValue;
                            rectangle.valueChanged(statins);
                        });
                    }
                }

                // Rosuvastatin
                TText {
                    key: "k_statins_rosuvastatin"
                    font.bold: true
                    Layout.fillWidth: false
                    Layout.preferredWidth: 150
                }

                Boolean {
                    booleanValue: statins.rosuvastatin
                    Layout.fillWidth: true
                    Layout.preferredHeight: 50
                    Component.onCompleted: {
                        onValueChanged.connect(function() {
                            statins.rosuvastatin = booleanValue;
                            rectangle.valueChanged(statins);
                        });
                    }
                }

                // Simvastatin
                TText {
                    key: "k_statins_simvastatin"
                    font.bold: true
                    Layout.fillWidth: false
                    Layout.preferredWidth: 150
                }

                Boolean {
                    booleanValue: statins.simvastatin
                    Layout.fillWidth: true
                    Layout.preferredHeight: 50
                    Component.onCompleted: {
                        onValueChanged.connect(function() {
                            statins.simvastatin = booleanValue;
                            rectangle.valueChanged(statins);
                        });
                    }
                }

            }

        }

    }

}
