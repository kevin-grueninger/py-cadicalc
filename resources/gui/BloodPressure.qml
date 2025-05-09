import QtQuick 2.15
import QtQuick.Controls 2.15
import QtQuick.Layouts 2.15

Rectangle {
    id: rectangle
    
    property var bloodPressure: {}
    signal valueChanged(var value)
    
    color: Style.backgroundColor
    anchors.fill: parent
    
    ColumnLayout {
        spacing: Style.defaultMargin
        anchors.fill: parent
        anchors.margins: Style.smallMargin
        
        Rectangle {
            color: Style.panel.backgroundColor
            border.color: Style.panel.borderColor
            border.width: Style.panel.borderWidth
            radius: Style.panel.borderRadius
            Layout.fillWidth: true
            Layout.preferredHeight: bloodPressureGrid.implicitHeight + Style.largePadding
            
            GridLayout {
                id: bloodPressureGrid
                anchors.fill: parent
                anchors.margins: Style.defaultPadding
                rows: 1
                columns: 4
                columnSpacing: Style.defaultMargin
                  TText {
                    key: "k_systolic"
                    font.bold: true
                    color: Style.textColor
                    Layout.fillWidth: false
                    Layout.preferredWidth: 120
                }
                
                RowLayout {
                    spacing: Style.smallMargin
                    
                    TextField {
                        id: systolicField
                        text: bloodPressure.dict.systolic.value.toString()
                        Layout.preferredWidth: 80
                        validator: IntValidator {
                            bottom: 0
                        }
                        
                        background: Rectangle {
                            color: Style.textField.backgroundColor
                            border.color: Style.textField.borderColor
                            border.width: Style.textField.borderWidth
                            radius: Style.textField.borderRadius
                        }
                        
                        color: Style.textField.textColor
                        font.family: Style.fontFamily
                        font.pixelSize: Style.fontSizeDefault
                        selectByMouse: true
                    }
                    
                    Text {
                        text: "mmHg"
                        color: Style.textColor
                        font.family: Style.fontFamily
                        font.pixelSize: Style.fontSizeDefault
                    }
                }
                  TText {
                    key: "k_diastolic"
                    font.bold: true
                    color: Style.textColor
                    Layout.fillWidth: false
                    Layout.preferredWidth: 120
                }
                
                RowLayout {
                    spacing: Style.smallMargin
                    
                    TextField {
                        id: diastolicField
                        text: bloodPressure.dict.diastolic.value.toString()
                        Layout.preferredWidth: 80
                        validator: IntValidator {
                            bottom: 0
                        }
                        
                        background: Rectangle {
                            color: Style.textField.backgroundColor
                            border.color: Style.textField.borderColor
                            border.width: Style.textField.borderWidth
                            radius: Style.textField.borderRadius
                        }
                        
                        color: Style.textField.textColor
                        font.family: Style.fontFamily
                        font.pixelSize: Style.fontSizeDefault
                        selectByMouse: true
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
    
    Component.onCompleted: {
        systolicField.textChanged.connect(function() {
            bloodPressure.dict.systolic.value = parseInt(systolicField.text);
            valueChanged(bloodPressure);
        });
        diastolicField.textChanged.connect(function() {
            bloodPressure.dict.diastolic.value = parseInt(diastolicField.text);
            valueChanged(bloodPressure);
        });
    }
}
