import Gui 1.0
import QtQuick 2.15
import QtQuick.Controls 2.15
import QtQuick.Layouts 2.15

ContentRect {
    id: rectangle

    property var bloodPressure: {
    }

    signal valueChanged(var value)

    onBloodPressureChanged: {
        // Update the text fields when the bloodPressure property changes from Python
        if (bloodPressure && bloodPressure.systolic && typeof bloodPressure.systolic.value !== 'undefined' && bloodPressure.systolic.value !== null)
            systolicField.text = String(bloodPressure.systolic.value);
        else
            systolicField.text = "";
        if (bloodPressure && bloodPressure.diastolic && typeof bloodPressure.diastolic.value !== 'undefined' && bloodPressure.diastolic.value !== null)
            diastolicField.text = String(bloodPressure.diastolic.value);
        else
            diastolicField.text = "";
    }
    Component.onCompleted: {
        systolicField.textChanged.connect(function() {
            if (bloodPressure) {
                if (typeof bloodPressure.systolic !== 'object' || bloodPressure.systolic === null)
                    bloodPressure.systolic = {
                    "qt_type": "int"
                };

                var val = parseInt(systolicField.text, 10);
                if (systolicField.text === "")
                    bloodPressure.systolic.value = null;
                else if (!isNaN(val))
                    bloodPressure.systolic.value = val;
                else
                    bloodPressure.systolic.value = null;
                // Ensure the bloodPressure object has the correct qt_type
                bloodPressure.qt_type = "BloodPressure";
                valueChanged(bloodPressure);
            }
        });
        diastolicField.textChanged.connect(function() {
            if (bloodPressure) {
                if (typeof bloodPressure.diastolic !== 'object' || bloodPressure.diastolic === null)
                    bloodPressure.diastolic = {
                    "qt_type": "int"
                };

                var val = parseInt(diastolicField.text, 10);
                if (diastolicField.text === "")
                    bloodPressure.diastolic.value = null;
                else if (!isNaN(val))
                    bloodPressure.diastolic.value = val;
                else
                    bloodPressure.diastolic.value = null;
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

                    CTextField {
                        id: systolicField

                        text: (bloodPressure && bloodPressure.systolic && typeof bloodPressure.systolic.value !== 'undefined' && bloodPressure.systolic.value !== null) ? String(bloodPressure.systolic.value) : ""
                        Layout.preferredWidth: 80
                        color: Style.textField.textColor
                        font.family: Style.fontFamily
                        font.pixelSize: Style.fontSizeDefault
                        selectByMouse: true
                        implicitHeight: Style.inputFieldHeight // Added explicit height
                        height: Style.inputFieldHeight // Added explicit height

                        validator: IntValidator {
                            bottom: 0
                        }

                        background: Rectangle {
                            color: Style.textField.backgroundColor
                            border.color: Style.textField.borderColor
                            border.width: Style.textField.borderWidth
                            radius: Style.textField.borderRadius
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

                    CTextField {
                        id: diastolicField

                        text: (bloodPressure && bloodPressure.diastolic && typeof bloodPressure.diastolic.value !== 'undefined' && bloodPressure.diastolic.value !== null) ? String(bloodPressure.diastolic.value) : ""
                        Layout.preferredWidth: 80
                        color: Style.textField.textColor
                        font.family: Style.fontFamily
                        font.pixelSize: Style.fontSizeDefault
                        selectByMouse: true
                        implicitHeight: Style.inputFieldHeight // Added explicit height
                        height: Style.inputFieldHeight // Added explicit height

                        validator: IntValidator {
                            bottom: 0
                        }

                        background: Rectangle {
                            color: Style.textField.backgroundColor
                            border.color: Style.textField.borderColor
                            border.width: Style.textField.borderWidth
                            radius: Style.textField.borderRadius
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
