import QtQuick 2.15
import QtQuick.Controls 2.15
import QtQuick.Layouts 2.15

Rectangle {
    id: heartInsufficiencyComponent

    property var value
    property string storedNyhaStage: ""
    property bool storedTreatmentInHospital: false
    property bool storedFirstDiagnosis: false

    border.color: "black"
    border.width: 1

    Component.onCompleted: {
        storedNyhaStage = value.nyha_stage || "I";
        
        if (typeof value.treatment_in_hospital === "string") {
            storedTreatmentInHospital = value.treatment_in_hospital === translate.tr("k_yes");
        } else {
            storedTreatmentInHospital = false;
        }
        
        if (typeof value.first_diagnosis === "string") {
            storedFirstDiagnosis = value.first_diagnosis === translate.tr("k_yes");
        } else {
            storedFirstDiagnosis = false;
        }
    }

    GridLayout {
        columns: 2
        Layout.fillWidth: true
        Layout.fillHeight: true

        TText {
            key: "k_nyha"
            font.bold: true
        }

        ComboBox {
            id: nyhaComboBox
            model: ["I", "II", "III", "IV"]
            
            Component.onCompleted: {
                currentIndex = model.indexOf(storedNyhaStage) >= 0 ? 
                    model.indexOf(storedNyhaStage) : 0;
            }
            
            onCurrentIndexChanged: {
                storedNyhaStage = model[currentIndex];
                value.nyha_stage = storedNyhaStage;
            }
        }

        TText {
            key: "k_treatment_in_hospital"
            font.bold: true
        }

        RowLayout {
            ComboBox {
                id: treatmentComboBox
                property var _data: [translate.tr("k_yes"), translate.tr("k_no")]
                model: _data
                
                Component.onCompleted: {
                    currentIndex = storedTreatmentInHospital ? 0 : 1;
                }
                
                onCurrentIndexChanged: {
                    storedTreatmentInHospital = (currentIndex === 0);
                    value.treatment_in_hospital = _data[currentIndex];
                }
                
                Connections {
                    target: translate
                    function onLanguageChanged() {
                        var previousValue = storedTreatmentInHospital;
                        treatmentComboBox._data = [translate.tr("k_yes"), translate.tr("k_no")];
                        treatmentComboBox.model = treatmentComboBox._data;
                        treatmentComboBox.currentIndex = previousValue ? 0 : 1;
                    }
                }
            }

            DatePickerToggle {
                selectedDate: value.treatment_in_hospital.data ? value.treatment_in_hospital.data : new Date()
            }
        }

        TText {
            key: "k_first_diagnosis"
            font.bold: true
        }

        ComboBox {
            id: diagnosisComboBox
            property var _data: [translate.tr("k_yes"), translate.tr("k_no")]
            model: _data
            
            Component.onCompleted: {
                currentIndex = storedFirstDiagnosis ? 0 : 1;
            }
            
            onCurrentIndexChanged: {
                storedFirstDiagnosis = (currentIndex === 0);
                value.first_diagnosis = _data[currentIndex];
            }

            Connections {
                target: translate
                function onLanguageChanged() {
                    var previousValue = storedFirstDiagnosis;
                    diagnosisComboBox._data = [translate.tr("k_yes"), translate.tr("k_no")];
                    diagnosisComboBox.model = diagnosisComboBox._data;
                    diagnosisComboBox.currentIndex = previousValue ? 0 : 1;
                }
            }
        }
    }
}
