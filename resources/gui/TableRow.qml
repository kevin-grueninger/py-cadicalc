pragma ComponentBehavior: Bound
import QtQuick 2.15
import QtQuick.Controls 2.15
import QtQuick.Layouts 2.15
import Cadicalc 1.0


Rectangle {
    id: tableRow

    property string name: ""
    property var value: null
    property bool isValid: true
    property bool editable: true
    property string errorMessage: ""

    Layout.fillWidth: true
    Layout.fillHeight: true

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

        TableCell {
            editable: tableRow.editable
            text: valueLoader.value["value"] ? valueLoader.value["value"].toString() : translate.tr("k_na")
            Layout.fillWidth: true
            Layout.fillHeight: true
            Component.onCompleted: {
                tableRow.height = 50;
    Component {
        id: stringComponent
        Rectangle {
            anchors.fill: parent
            anchors.verticalCenter: parent.verticalCenter
            border.color: "#000000"
            border.width: 1
            TextInput {
                anchors.fill: parent
                anchors.verticalCenter: parent.verticalCenter
                property string validatedText: ""
                id: textInput
                text: valueLoader.value["value"] ? valueLoader.value["value"].toString() : translate.tr("k_na")
                selectByMouse: true // Make text selectable
                verticalAlignment: Text.AlignVCenter
                onTextChanged: {
                    console.log("Text changed to: " + textInput.text);
                    if (textInput.text !== textInput.validatedText) {
                        textInput.validatedText = textInput.text;
                onActiveFocusChanged: {
                    if (activeFocus) {
                    } else {
                        if (textInput.text !== textInput.validatedText) {
                            textInput.text = "Test";
                            // Notify any listeners that the value has changed
                            valueLoader.value["value"] = textInput.text;
    }

    Component {
        id: complexTypeComponent
        MultiLineCell {
            value: valueLoader.value.dict
            editable: tableRow.editable
            Layout.fillWidth: true
            Component.onCompleted: {
                tableRow.height = Object.keys(valueLoader.value.dict).length * 25;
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
            }
        }



    }

    Component {
        id: booleanComponent

        Boolean {
            booleanValue: valueLoader.value
            Layout.fillWidth: true
            
            Component.onCompleted: {
                tableRow.height = 50;

            }
        }

    }

    Component {
        id: drugComponent

        DrugCell {
            drug: valueLoader.value
            editable: tableRow.editable
            Layout.fillWidth: true
            Component.onCompleted: {
                tableRow.height = 100;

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

            }

        }

    }

    Component {
        id: bloodPressureComponent

        BloodPressure {
            bloodPressure: valueLoader.value
            Layout.fillWidth: true
            Component.onCompleted: {
                tableRow.height = 50;
            }
        }

    }

    Component {
        id: diureticsComponent

        Diuretics {
            diuretics: valueLoader.value.dict
            editable: tableRow.editable
            Layout.fillWidth: true
            Layout.fillHeight: true
            Component.onCompleted: {
                tableRow.height = 250;
            }
        }

    }

    Component {
        id: statinsComponent

        Statins {
            statins: valueLoader.value.dict
            Layout.fillWidth: true
            Component.onCompleted: {
                tableRow.height = 150;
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
            }
        }

    }

    Component {
        id: heartInsufficiencyComponent

        HeartInsufficiency {
            value: valueLoader.value.dict
            Layout.fillWidth: true
            Component.onCompleted: {
                tableRow.height = 100;
            }
        }

    }

    Component {
        id: embolicVascularOcclusionComponent

        EmbolicVascularOcclusion {
            embolicVascularOcclusion: valueLoader.value.dict
            Layout.fillWidth: true
            Component.onCompleted: {
                tableRow.height = 50;
            }
        }

    }

    Component {
        id: antiplateletTherapyComponent

        AntiplateletTherapy {
            dict: valueLoader.value.dict
            editable: tableRow.editable
            Component.onCompleted: {
                tableRow.height = 100;
            }
        }
    }
}

