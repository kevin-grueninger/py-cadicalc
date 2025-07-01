import Gui 1.0
import QtQuick 2.15
import QtQuick.Controls 2.15
import QtQuick.Layouts 2.15
import "Base"

ContentRect {
    id: rectangle

    property var bloodPressure: {
    }

    signal valueChanged(var value)

    onBloodPressureChanged: {
        // Update the text fields when the bloodPressure property changes from Python
        if (bloodPressure && bloodPressure.systolic && typeof bloodPressure.systolic.value !== 'undefined' && bloodPressure.systolic.value !== null)
            systolicField.value = bloodPressure.systolic.value;
        else
            systolicField.value = null;
        if (bloodPressure && bloodPressure.diastolic && typeof bloodPressure.diastolic.value !== 'undefined' && bloodPressure.diastolic.value !== null)
            diastolicField.value = bloodPressure.diastolic.value;
        else
            diastolicField.value = null;
    }
    Component.onCompleted: {
        systolicField.valueEdited.connect(function(numValue) {
            if (bloodPressure) {
                if (typeof bloodPressure.systolic !== 'object' || bloodPressure.systolic === null)
                    bloodPressure.systolic = {
                    "qt_type": "int"
                };

                bloodPressure.systolic.value = numValue;
                // Ensure the bloodPressure object has the correct qt_type
                bloodPressure.qt_type = "BloodPressure";
                valueChanged(bloodPressure);
            }
        });
        diastolicField.valueEdited.connect(function(numValue) {
            if (bloodPressure) {
                if (typeof bloodPressure.diastolic !== 'object' || bloodPressure.diastolic === null)
                    bloodPressure.diastolic = {
                    "qt_type": "int"
                };

                bloodPressure.diastolic.value = numValue;
                // Ensure the bloodPressure object has the correct qt_type
                bloodPressure.qt_type = "BloodPressure";
                valueChanged(bloodPressure);
            }
        });
    }

    ColumnLayout {
        id: outerLayout

        ContentRect {
            Layout.fillWidth: true
            fillParentWidth: false

            GridLayout {
                id: bloodPressureGrid

                rows: 1
                columns: 4
                columnSpacing: Style.smallMargin // Reduced from Style.defaultMargin
                rowSpacing: Style.smallMargin

                TText {
                    key: "k_systolic"
                    font.bold: true
                    color: Style.textColor
                    Layout.fillWidth: false
                    Layout.preferredWidth: 80 // Reduced from 120
                    Layout.preferredHeight: Style.inputFieldHeight
                    verticalAlignment: Text.AlignVCenter
                    horizontalAlignment: Text.AlignRight // Added to align text closer to the input field
                }

                RowLayout {
                    spacing: 2 // Reduced from Style.smallMargin
                    Layout.fillWidth: true
                    Layout.preferredHeight: Style.inputFieldHeight

                    NumberField {
                        id: systolicField

                        text: (bloodPressure && bloodPressure.systolic && typeof bloodPressure.systolic.value !== 'undefined' && bloodPressure.systolic.value !== null) ? bloodPressure.systolic.value : null
                        Layout.preferredWidth: 80
                        implicitHeight: Style.inputFieldHeight
                        minValue: 0
                        maxValue: 300
                        decimalPlaces: 0
                    }

                    Text {
                        text: "mmHg"
                        color: Style.textColor
                        font.family: Style.fontFamily
                        font.pixelSize: Style.fontSizeDefault
                        verticalAlignment: Text.AlignVCenter // Added for vertical centering
                    }

                }

                TText {
                    key: "k_diastolic"
                    font.bold: true
                    color: Style.textColor
                    Layout.fillWidth: false
                    Layout.preferredWidth: 80 // Reduced from 120
                    Layout.preferredHeight: Style.inputFieldHeight
                    verticalAlignment: Text.AlignVCenter
                    horizontalAlignment: Text.AlignRight // Added to align text closer to the input field
                }

                RowLayout {
                    spacing: 2 // Reduced from Style.smallMargin
                    Layout.fillWidth: true
                    Layout.preferredHeight: Style.inputFieldHeight

                    NumberField {
                        id: diastolicField

                        text: (bloodPressure && bloodPressure.diastolic && typeof bloodPressure.diastolic.value !== 'undefined' && bloodPressure.diastolic.value !== null) ? bloodPressure.diastolic.value : null
                        Layout.preferredWidth: 80
                        implicitHeight: Style.inputFieldHeight
                        minValue: 0
                        maxValue: 300
                        decimalPlaces: 0
                    }

                    Text {
                        text: "mmHg"
                        color: Style.textColor
                        font.family: Style.fontFamily
                        font.pixelSize: Style.fontSizeDefault
                    }

                }

            }

        }

    }

}
