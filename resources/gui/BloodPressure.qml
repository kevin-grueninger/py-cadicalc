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
        if (bloodPressure && bloodPressure.dict && bloodPressure.dict.systolic && typeof bloodPressure.dict.systolic.value !== 'undefined' && bloodPressure.dict.systolic.value !== null)
            systolicField.value = bloodPressure.dict.systolic.value;
        else
            systolicField.value = null;
        if (bloodPressure && bloodPressure.dict && bloodPressure.dict.diastolic && typeof bloodPressure.dict.diastolic.value !== 'undefined' && bloodPressure.dict.diastolic.value !== null)
            diastolicField.value = bloodPressure.dict.diastolic.value;
        else
            diastolicField.value = null;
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
                        onValueEdited: function(numValue) {
                            if (bloodPressure) {
                                if (typeof bloodPressure.dict !== 'object' || bloodPressure.dict === null)
                                    bloodPressure.dict = {};
                                if (typeof bloodPressure.dict.systolic !== 'object' || bloodPressure.dict.systolic === null)
                                    bloodPressure.dict.systolic = {"qt_type": "int"};
                                bloodPressure.dict.systolic.value = numValue;
                                bloodPressure.qt_type = "BloodPressure";
                                rectangle.valueChanged(bloodPressure);
                            }
                        }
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
                        onValueEdited: function(numValue) {
                            if (bloodPressure) {
                                if (typeof bloodPressure.dict !== 'object' || bloodPressure.dict === null)
                                    bloodPressure.dict = {};
                                if (typeof bloodPressure.dict.diastolic !== 'object' || bloodPressure.dict.diastolic === null)
                                    bloodPressure.dict.diastolic = {"qt_type": "int"};
                                bloodPressure.dict.diastolic.value = numValue;
                                bloodPressure.qt_type = "BloodPressure";
                                rectangle.valueChanged(bloodPressure);
                            }
                        }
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
