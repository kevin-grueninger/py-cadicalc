import QtQuick 2.15
import QtQuick.Controls 2.15
import QtQuick.Layouts 2.15
import Cadicalc 1.0
import "." as Gui

Rectangle {
    id: tableRow

    property string name: ""
    property var value: null
    property bool isValid: true
    property bool editable: true
    property string errorMessage: ""

    Layout.fillWidth: true
    Layout.fillHeight: true

    signal tableRowChanged(var value)
    signal validationError(var errorReport)

    Loader {
        id: valueLoader
        
        width: parent.width
        height: parent.height

        property var value: tableRow.value

        function getValueType(value) {
            if (typeof value === "object" && value !== null) {
                var _type = value["qt_type"]
                if (_type === undefined)  {
                    return simpleValueComponent;
                }
                switch (value["qt_type"]) {
                    case "int":
                    case "double":
                        return simpleValueComponent;
                    case "string":
                    case "str":
                        return stringComponent;
                    case "date":
                        return dateComponent;
                    case "Drug":
                        return drugComponent;
                    case "bool":
                    case "Boolean":
                        return booleanComponent;
                    case "Enum":
                        return enumComponent;
                    case "BloodPressure":
                        return bloodPressureComponent;
                    case "Diuretics":
                        return diureticsComponent;
                    case "Statins":
                        return statinsComponent;
                    case "Cholesterol":
                        return cholesterolComponent;
                    case "HeartInsufficiency":
                        return heartInsufficiencyComponent;
                    case "EmbolicVascularOcclusion":
                        return embolicVascularOcclusionComponent;
                    case "dict":
                        return complexTypeComponent;
                    case "AntiplateletTherapy":
                        return antiplateletTherapyComponent;
                    default:
                        return simpleValueComponent;
                }
            }

            return simpleValueComponent;
        }

        sourceComponent: getValueType(value)

    }
    
    Component {
        id: simpleValueComponent

        Rectangle {
            color: Style.table.backgroundColor
            anchors.fill: parent
            
            ColumnLayout {
                spacing: Style.defaultMargin
                anchors.fill: parent
                anchors.margins: Style.smallMargin
                
                Rectangle {
                    color: Style.fieldBackgroundColor
                    border.color: tableRow.isValid ? Style.borderColor : Style.borderColorError
                    border.width: Style.borderWidth
                    radius: Style.borderRadius
                    Layout.fillWidth: true
                    Layout.fillHeight: true
                    
                    TableCell {
                        anchors.fill: parent
                        anchors.margins: Style.smallPadding
                        editable: tableRow.editable
                        text: valueLoader.value["value"] ? valueLoader.value["value"].toString() : translate.tr("k_na")
                        border.width: 0
                    }
                }
            }
            
            // Error popup below the cell if invalid
            Popup {
                id: validationPopup
                x: 0
                y: parent.height
                width: parent.width
                visible: !tableRow.isValid && tableRow.errorMessage && tableRow.errorMessage.length > 0
                modal: false
                focus: false
                background: Rectangle {
                    color: Style.textColorError
                    opacity: 0.1
                    border.color: Style.borderColorError
                    border.width: Style.borderWidth
                    radius: Style.borderRadius
                }
                contentItem: Text {
                    text: tableRow.errorMessage
                    color: Style.textColorError
                    wrapMode: Text.Wrap
                    font.pixelSize: Style.fontSizeSmall
                    padding: Style.smallPadding
                }

                onVisibleChanged: {
                    if (visible) {
                        console.log("Validation error: " + tableRow.errorMessage);
                    }
                }
            }

            Component.onCompleted: {
                tableRow.height = 50;
                
                // Connect to TableCell's valueChanged signal
                var tableCell = findChild(this, "TableCell");
                if (tableCell) {
                    tableCell.valueChanged.connect(function(value) {
                        console.log("Value changed to: " + value);
                        valueLoader.value["value"] = value;
                        tableRowChanged(valueLoader.value);
                    });
                }

                validationError.connect(function(errorReport) {
                    console.log("Validation result: " + JSON.stringify(errorReport));
                    tableRow.isValid = false;
                    tableRow.errorMessage = errorReport.errorMessage;
                    validationPopup.visible = true;
                });
            }
            
            // Function to find child component by type
            function findChild(parent, typeName) {
                for (var i = 0; i < parent.children.length; i++) {
                    var child = parent.children[i];
                    if (child.toString().indexOf(typeName) !== -1) {
                        return child;
                    }
                    
                    var found = findChild(child, typeName);
                    if (found) return found;
                }                return null;
            }
        }
    }
    
    Component {
        id: stringComponent
        
        Rectangle {
            color: Style.table.backgroundColor
            anchors.fill: parent
            
            ColumnLayout {
                spacing: Style.defaultMargin
                anchors.fill: parent
                anchors.margins: Style.smallMargin
                
                Rectangle {
                    color: Style.fieldBackgroundColor
                    border.color: Style.borderColor
                    border.width: Style.borderWidth
                    radius: Style.borderRadius
                    Layout.fillWidth: true
                    Layout.fillHeight: true
                    
                    TextInput {
                        id: textInput
                        property string validatedText: ""
                        
                        anchors.fill: parent
                        anchors.margins: Style.defaultPadding
                        text: valueLoader.value["value"] ? valueLoader.value["value"].toString() : translate.tr("k_na")
                        selectByMouse: true
                        verticalAlignment: Text.AlignVCenter
                        color: Style.textColor
                        font.family: Style.fontFamily
                        font.pixelSize: Style.fontSizeDefault
                        
                        onTextChanged: {
                            if (textInput.text !== textInput.validatedText) {
                                textInput.validatedText = textInput.text;
                                valueLoader.value["value"] = textInput.text;
                                tableRowChanged(valueLoader.value["value"]);
                            }
                        }
                        
                        onActiveFocusChanged: {
                            if (!activeFocus && textInput.text !== textInput.validatedText) {
                                textInput.validatedText = textInput.text;
                                valueLoader.value["value"] = textInput.text;
                                tableRowChanged(valueLoader.value["value"]);
                            }
                        }
                    }
                }
            }
            
            Component.onCompleted: {
                tableRow.height = Style.table.rowHeight;
            }
        }
    }

    Component {
        id: complexTypeComponent
        MultiLineCell {
            value: valueLoader.value.dict
            editable: tableRow.editable
            
            Component.onCompleted: {
                tableRow.height = Object.keys(valueLoader.value.dict).length * 25;
                valueChanged.connect(function() {
                    tableRowChanged(value);
                });
            }
        }

    }

    Component {
        id: enumComponent

        EnumComponent {
            anchors.fill: parent
            enumValue: valueLoader.value

            Component.onCompleted: {
                tableRow.height = 50;
                valueChanged.connect(function() {
                    tableRowChanged(enumValue);
                });
            }
        }



    }    Component {
        id: booleanComponent

        Boolean {
            booleanValue: valueLoader.value
            Layout.fillWidth: true
            
            Component.onCompleted: {
                tableRow.height = 50;

                valueChanged.connect(function() {
                    valueLoader.value["value"] = booleanValue;
                    tableRowChanged(valueLoader.value);
                });
            }
        }
    }
    
    Component {
        id: drugComponent
        Rectangle {
            color: Style.fieldBackgroundColor
            border.color: Style.borderColor
            border.width: Style.borderWidth
            radius: Style.borderRadius
            Layout.fillWidth: true
            Layout.fillHeight: true

            DrugCell {
                id: drugCellInstance
                anchors.fill: parent
                anchors.margins: Style.smallPadding
                drug: valueLoader.value
                editable: tableRow.editable
                Layout.fillWidth: true
                
                Component.onCompleted: {
                    tableRow.height = Style.table.rowHeight;

                    valueChanged.connect(function() {
                        tableRowChanged(drug);
                    });
                }
            }
        }
    }

    Component {
        id: dateComponent

        DatePickerToggle {
            selectedDateObject: valueLoader.value
            width: parent.width
            Layout.fillWidth: true
            Layout.fillHeight: true

            Component.onCompleted: {
                tableRow.height = 50;

                valueChanged.connect(function() {
                    tableRowChanged(selectedDateObject);
                });
            }

        }

    }

    Component {
        id: bloodPressureComponent

        BloodPressure {
            bloodPressure: valueLoader.value
            Layout.fillWidth: true
            Component.onCompleted: {
                tableRow.height = 100;

                valueChanged.connect(function() {
                    tableRowChanged(bloodPressure);
                });
            }

        }

    }

    Component {
        id: diureticsComponent

        Diuretics {
            diuretics: valueLoader.value.dict
            editable: tableRow.editable
            anchors.fill: parent
            Component.onCompleted: {
                tableRow.height = 300;
                valueChanged.connect(function() {
                    tableRowChanged(diuretics);
                });
            }
        }
    }

    Component {
        id: statinsComponent

        Statins {
            statins: valueLoader.value.dict
            Layout.fillWidth: true
            Component.onCompleted: {
                tableRow.height = 350;

                valueChanged.connect(function() {
                    tableRowChanged(statins);
                });
            }
        }

    }

    Component {
        id: cholesterolComponent

        Cholesterol {
            cholesterol: valueLoader.value.dict
            Layout.fillWidth: true
            Component.onCompleted: {
                tableRow.height = 75;
                valueChanged.connect(function() {
                    cholesterol.hdl.value = hdl.text;
                    tableRowChanged(cholesterol);
                });
            }
        }

    }

    Component {
        id: heartInsufficiencyComponent

        HeartInsufficiency {
            value: valueLoader.value.dict
            Layout.fillWidth: true
            Component.onCompleted: {
                tableRow.height = 150;

                valueChanged.connect(function() {
                    tableRowChanged(value);
                });
            }
        }


    }

    Component {
        id: embolicVascularOcclusionComponent

        EmbolicVascularOcclusion {
            embolicVascularOcclusion: valueLoader.value.dict
            Layout.fillWidth: true
            Component.onCompleted: {
                tableRow.height = 125;

                tableRowChanged(embolicVascularOcclusion);
            }
        }

    }

    Component {
        id: antiplateletTherapyComponent

        AntiplateletTherapy {
            dict: valueLoader.value.dict
            editable: tableRow.editable
            Component.onCompleted: {
                tableRow.height = 300;

                valueChanged.connect(function() {
                    tableRowChanged(dict);
                });
            }
        }
    }

    
}

