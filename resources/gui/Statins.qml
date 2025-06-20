import Gui 1.0
import QtQuick 2.15
import QtQuick.Controls 2.15
import QtQuick.Layouts 2.15

// Root component
ContentRect {
    id: statinsComponent

    property var statins

    signal valueChanged(var value)

    GridLayout {
        id: statinsGrid

        anchors.left: parent.left
        anchors.right: parent.right
        anchors.top: parent.top
        columns: 2
        rowSpacing: Style.smallMargin
        columnSpacing: Style.defaultMargin

        // Atorvastatin
        TText {
            key: "k_statins_atorvastatin"
            font.bold: true
            Layout.fillWidth: false
            Layout.preferredWidth: 150
        }

        Boolean {
            booleanValue: statins.atorvastatin
            fillParentWidth: false
            onValueChanged: function(value) {
                statins.atorvastatin = value;
                // Ensure the statins object has the correct qt_type
                statins.qt_type = "Statins";
                statinsComponent.valueChanged(statins);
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
            fillParentWidth: false
            onValueChanged: function(value) {
                statins.fluvastatin = value;
                // Ensure the statins object has the correct qt_type
                statins.qt_type = "Statins";
                statinsComponent.valueChanged(statins);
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
            fillParentWidth: false
            onValueChanged: function(value) {
                // CORRECTED: Formal parameter
                statins.lovastatin = value;
                // Ensure the statins object has the correct qt_type
                statins.qt_type = "Statins";
                statinsComponent.valueChanged(statins);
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
            fillParentWidth: false
            onValueChanged: function(value) {
                // CORRECTED: Formal parameter
                statins.pravastatin = value;
                // Ensure the statins object has the correct qt_type
                statins.qt_type = "Statins";
                statinsComponent.valueChanged(statins);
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
            fillParentWidth: false
            onValueChanged: function(value) {
                // CORRECTED: Formal parameter
                statins.rosuvastatin = value;
                // Ensure the statins object has the correct qt_type
                statins.qt_type = "Statins";
                statinsComponent.valueChanged(statins);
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
            fillParentWidth: false
            onValueChanged: function(value) {
                statins.simvastatin = value;
                // Ensure the statins object has the correct qt_type
                statins.qt_type = "Statins";
                statinsComponent.valueChanged(statins);
            }
        }

    }

}
