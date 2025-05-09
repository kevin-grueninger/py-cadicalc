import QtQuick 2.15
import QtQuick.Controls 2.15
import QtQuick.Layouts 2.15
import "." as Gui

Rectangle {
    id: heartInsufficiencyComponent

    property var value
    property string storedNyhaStage: ""
    property bool storedTreatmentInHospital: false
    property bool storedFirstDiagnosis: false

    color: Style.backgroundColor
    anchors.fill: parent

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
    
    ColumnLayout {
        spacing: Style.defaultMargin
        anchors.fill: parent
        anchors.margins: Style.defaultPadding
        
        Rectangle {
            color: Style.panel.backgroundColor
            border.color: Style.panel.borderColor
            border.width: Style.panel.borderWidth
            radius: Style.panel.borderRadius
            Layout.fillWidth: true
            Layout.preferredHeight: heartInsufficiencyGrid.implicitHeight + Style.defaultMargin
            
            GridLayout {
                id: heartInsufficiencyGrid
                anchors.fill: parent
                anchors.margins: Style.defaultPadding
                columns: 2
                rowSpacing: Style.smallMargin
                columnSpacing: Style.defaultMargin
                
                TText {
                    key: "k_nyha"
                    font.bold: true
                    color: Style.textColor
                    Layout.fillWidth: false
                    Layout.preferredWidth: 150
                }
                
                ComboBox {
                    id: nyhaComboBox
                    model: ["I", "II", "III", "IV"]
                    Layout.fillWidth: true
                    
                    // Apply styling from Style singleton
                    background: Rectangle {
                        color: parent.enabled ? Style.comboBox.backgroundColor : Style.comboBox.backgroundColorDisabled
                        border.color: parent.enabled ? (parent.focus ? Style.comboBox.borderColorFocus : Style.comboBox.borderColor) : Style.comboBox.borderColorDisabled
                        border.width: Style.comboBox.borderWidth
                        radius: Style.comboBox.borderRadius
                    }
                    
                    contentItem: Text {
                        leftPadding: 10
                        rightPadding: nyhaComboBox.indicator.width + nyhaComboBox.spacing
                        text: nyhaComboBox.displayText
                        font.family: Style.fontFamily
                        font.pixelSize: Style.fontSizeDefault
                        color: nyhaComboBox.enabled ? Style.comboBox.textColor : Style.comboBox.textColorDisabled
                        verticalAlignment: Text.AlignVCenter
                        elide: Text.ElideRight
                    }
                    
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
                    color: Style.textColor
                    Layout.fillWidth: false
                    Layout.preferredWidth: 150
                }

                RowLayout {
                    Layout.fillWidth: true                    
                    spacing: 8
                    
                    ComboBox {
                        id: treatmentComboBox
                        property var _data: [translate.tr("k_yes"), translate.tr("k_no")]
                        model: _data
                        Layout.preferredWidth: 100
                        
                        // Apply styling from Style singleton
                        background: Rectangle {
                            color: parent.enabled ? Style.comboBox.backgroundColor : Style.comboBox.backgroundColorDisabled
                            border.color: parent.enabled ? (parent.focus ? Style.comboBox.borderColorFocus : Style.comboBox.borderColor) : Style.comboBox.borderColorDisabled
                            border.width: Style.comboBox.borderWidth
                            radius: Style.comboBox.borderRadius
                        }
                        
                        contentItem: Text {
                            leftPadding: 10
                            rightPadding: treatmentComboBox.indicator.width + treatmentComboBox.spacing
                            text: treatmentComboBox.displayText
                            font.family: Style.fontFamily
                            font.pixelSize: Style.fontSizeDefault
                            color: treatmentComboBox.enabled ? Style.comboBox.textColor : Style.comboBox.textColorDisabled
                            verticalAlignment: Text.AlignVCenter
                            elide: Text.ElideRight
                        }
                        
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
                        Layout.fillWidth: true
                        // Using Style singleton styling
                        backgroundColor: Style.button.backgroundColor
                        borderColor: Style.button.borderColor
                        borderWidth: Style.button.borderWidth
                        borderRadius: Style.button.borderRadius
                        textColor: Style.button.textColor
                    }
                }
                
                TText {
                    key: "k_first_diagnosis"
                    font.bold: true
                    color: Style.textColor
                    Layout.fillWidth: false
                    Layout.preferredWidth: 150
                }
                
                ComboBox {
                    id: diagnosisComboBox
                    property var _data: [translate.tr("k_yes"), translate.tr("k_no")]
                    model: _data
                    Layout.fillWidth: true
                    
                    // Apply styling from Style singleton
                    background: Rectangle {
                        color: parent.enabled ? Style.comboBox.backgroundColor : Style.comboBox.backgroundColorDisabled
                        border.color: parent.enabled ? (parent.focus ? Style.comboBox.borderColorFocus : Style.comboBox.borderColor) : Style.comboBox.borderColorDisabled
                        border.width: Style.comboBox.borderWidth
                        radius: Style.comboBox.borderRadius
                    }
                    
                    contentItem: Text {
                        leftPadding: 10
                        rightPadding: diagnosisComboBox.indicator.width + diagnosisComboBox.spacing
                        text: diagnosisComboBox.displayText
                        font.family: Style.fontFamily
                        font.pixelSize: Style.fontSizeDefault
                        color: diagnosisComboBox.enabled ? Style.comboBox.textColor : Style.comboBox.textColorDisabled
                        verticalAlignment: Text.AlignVCenter
                        elide: Text.ElideRight
                    }
                    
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
    }
}
