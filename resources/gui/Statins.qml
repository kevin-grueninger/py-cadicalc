import QtQuick 2.15
import QtQuick.Controls 2.15
import QtQuick.Layouts 1.15

Item {
    property var statins

    Layout.fillWidth: true
    ColumnLayout {
        Layout.fillWidth: true
        RowLayout {
            Layout.fillWidth: true

            Text {
                text: translate.tr("k_statins_atorvastatin")
                font.bold: true
            }
            Boolean {
                booleanValue: statins.atorvastatin
                Layout.fillWidth: true
            }
        }
        RowLayout {
            Layout.fillWidth: true

            Text {
                text: translate.tr("k_statins_fluvastatin")
                font.bold: true
            }
            Boolean {
                booleanValue: statins.fluvastatin
                Layout.fillWidth: true
            }
        }
        RowLayout {
            Layout.fillWidth: true

            Text {
                text: translate.tr("k_statins_lovastatin")
                font.bold: true
            }

            Boolean {
                booleanValue: statins.lovastatin
                Layout.fillWidth: true
            }
        }

        RowLayout {
            Layout.fillWidth: true

            Text {
                text: translate.tr("k_statins_pravastatin")
                font.bold: true
            }

            Boolean {
                booleanValue: statins.pravastatin
                Layout.fillWidth: true
            }
        }

        RowLayout {
            Layout.fillWidth: true

            Text {
                text: translate.tr("k_statins_rosuvastatin")
                font.bold: true
            }

            Boolean {
                booleanValue: statins.rosuvastatin
                Layout.fillWidth: true
            }
        }

        RowLayout {
            Layout.fillWidth: true

            Text {
                text: translate.tr("k_statins_simvastatin")
                font.bold: true
            }

            Boolean {
                booleanValue: statins.simvastatin
                Layout.fillWidth: true
            }
        }
    }

}
