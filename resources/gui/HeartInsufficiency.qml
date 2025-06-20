import Cadicalc 1.0
import Gui 1.0
import QtQuick 2.15
import QtQuick.Controls 2.15
import QtQuick.Layouts 2.15

ContentRect {
    id: heartInsufficiencyRoot

    property var dict: ({
    })

    signal valueChanged(var value)

    Component.onCompleted: {
        if (dict) {
            // Initialize NYHA Stage ComboBox
            if (dict.nyha_stage !== undefined && dict.nyha_stage !== null && dict.nyha_stage >= 1 && dict.nyha_stage <= 4)
                nyhaStageComboBox.currentIndex = dict.nyha_stage - 1;
            else
                nyhaStageComboBox.currentIndex = 0;
            // Default to "I"
            // Initialize Treatment in Hospital ComboBox
            if (dict.treatment_in_hospital === null || dict.treatment_in_hospital === undefined)
                treatmentComboBox.currentIndex = 0;
            else if (dict.treatment_in_hospital === true)
                treatmentComboBox.currentIndex = 1;
            else
                treatmentComboBox.currentIndex = 2;
            // Initialize First Diagnosis DatePickerToggle
            if (dict.first_diagnosis) {
                var dateToSet = null;
                if (typeof dict.first_diagnosis === "string") {
                    // Add 'T00:00:00Z' to help JS Date constructor interpret as UTC date, not local.
                    // Or ensure the string is strictly YYYY-MM-DD and rely on Date parsing.
                    var parsedDate = new Date(dict.first_diagnosis);
                    if (!isNaN(parsedDate.dictOf())) {
                        // Check if the date string was just year-month-day, which JS Date parses as UTC
                        // but then converts to local time for methods like getDate().
                        // To avoid timezone issues, reconstruct from parts if it's a simple YYYY-MM-DD string.
                        var parts = dict.first_diagnosis.split('-');
                        if (parts.length === 3 && !dict.first_diagnosis.includes("T"))
                            dateToSet = new Date(parseInt(parts[0]), parseInt(parts[1]) - 1, parseInt(parts[2]));
                        else
                            dateToSet = parsedDate;
                    }
                } else if (dict.first_diagnosis instanceof Date)
                    dateToSet = dict.first_diagnosis;
                else if (typeof dict.first_diagnosis === 'object' && dict.first_diagnosis.hasOwnProperty('year') && dict.first_diagnosis.hasOwnProperty('month') && dict.first_diagnosis.hasOwnProperty('day'))
                    dateToSet = new Date(dict.first_diagnosis.year, dict.first_diagnosis.month - 1, dict.first_diagnosis.day);
                if (dateToSet && !isNaN(dateToSet.dictOf())) {
                    firstDiagnosisPicker.selectedDateObject = dateToSet;
                } else {
                    console.warn("HeartInsufficiency: Could not parse or invalid date:", JSON.stringify(dict.first_diagnosis));
                    firstDiagnosisPicker.selectedDateObject = null;
                }
            } else {
                firstDiagnosisPicker.selectedDateObject = null;
            }
        } else {
            // Default states if dict is null
            nyhaStageComboBox.currentIndex = 0;
            treatmentComboBox.currentIndex = 0;
            firstDiagnosisPicker.selectedDateObject = null;
        }
    }

    GridLayout {
        id: heartInsufficiencyGrid

        anchors.top: parent.top
        anchors.left: parent.left
        anchors.right: parent.right
        columns: 2
        columnSpacing: Style.defaultMargin
        rowSpacing: Style.smallMargin

        // Row 1: NYHA Stage
        TText {
            key: "k_nyha" // Translation key for "NYHA Stage"
            font.bold: true
            color: Style.textColor
            Layout.alignment: Qt.AlignLeft | Qt.AlignVCenter
            Layout.fillWidth: false
            Layout.preferredWidth: 150 // Consistent label width
        }

        CComboBox {
            id: nyhaStageComboBox

            model: ["I", "II", "III", "IV"]
            Layout.fillWidth: true
            Layout.minimumHeight: Style.inputFieldHeight || 30
            onCurrentIndexChanged: {
                if (heartInsufficiencyRoot.dict && currentIndex !== -1) {
                    heartInsufficiencyRoot.dict.nyha_stage = currentIndex + 1; // Map 0-3 to 1-4
                    // Ensure the dict has the correct qt_type
                    heartInsufficiencyRoot.dict.qt_type = "HeartInsufficiency";
                    heartInsufficiencyRoot.valueChanged(heartInsufficiencyRoot.dict);
                }
            }
        }

        // Row 2: Treatment in Hospital
        TText {
            key: "k_treatment_in_hospital" // Translation key
            font.bold: true
            color: Style.textColor
            Layout.alignment: Qt.AlignLeft | Qt.AlignVCenter
            Layout.fillWidth: false
            Layout.preferredWidth: 150
        }

        CComboBox {
            id: treatmentComboBox

            model: [translate.tr("k_unknown"), translate.tr("k_yes"), translate.tr("k_no")]
            Layout.fillWidth: true
            Layout.minimumHeight: Style.inputFieldHeight || 30
            onCurrentIndexChanged: {
                if (heartInsufficiencyRoot.dict && currentIndex !== -1) {
                    if (currentIndex === 0)
                        heartInsufficiencyRoot.dict.treatment_in_hospital = null;
                    else if (currentIndex === 1)
                        heartInsufficiencyRoot.dict.treatment_in_hospital = true;
                    else
                        heartInsufficiencyRoot.dict.treatment_in_hospital = false;
                    // Ensure the dict has the correct qt_type
                    heartInsufficiencyRoot.dict.qt_type = "HeartInsufficiency";
                    heartInsufficiencyRoot.valueChanged(heartInsufficiencyRoot.dict);
                }
            }
        }

        // Row 3: First Diagnosis Date
        TText {
            key: "k_first_diagnosis" // Translation key
            font.bold: true
            color: Style.textColor
            Layout.alignment: Qt.AlignLeft | Qt.AlignVCenter
            Layout.fillWidth: false
            Layout.preferredWidth: 150
        }

        DatePickerToggle {
            id: firstDiagnosisPicker

            Layout.fillWidth: true
            Layout.minimumHeight: Style.inputFieldHeight || 30
            onValueChanged: function(selectedDateObject) {
                if (heartInsufficiencyRoot.dict) {
                    if (selectedDateObject instanceof Date && !isNaN(selectedDateObject.getTime()))
                        heartInsufficiencyRoot.dict.first_diagnosis = Qt.formatDate(selectedDateObject, "yyyy-MM-dd");
                    else
                        heartInsufficiencyRoot.dict.first_diagnosis = null;
                    // Ensure the dict has the correct qt_type
                    heartInsufficiencyRoot.dict.qt_type = "HeartInsufficiency";
                    heartInsufficiencyRoot.valueChanged(heartInsufficiencyRoot.dict);
                }
            }
        }

    }

}
