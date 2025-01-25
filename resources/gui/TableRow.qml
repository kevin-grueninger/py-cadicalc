pragma ComponentBehavior: Bound
import QtQuick 2.15
import QtQuick.Controls 2.15
import QtQuick.Layouts 2.15
import Cadicalc 1.0

Rectangle {
    id: tableRow

    property string name: ""
    property var value: null
    property string type: "Simple"
    property bool isValid: true
    
    property bool editable: true
    
    anchors.fill: parent

    RowLayout {
        anchors.fill: parent
        spacing: 5

        TableCell {
            Layout.preferredWidth: parent.width * 0.4
            text: tableRow.name
            editable: false
            fontBold: true
        }

        Loader {
            id: valueLoader
            Layout.preferredWidth: parent.width * 0.6
            Layout.fillHeight: true
            Layout.fillWidth: true
            

            sourceComponent: {
                if (typeof value === "object" && value !== null) {
                    switch (value["qt_type"]) {
                        case "int":
                        case "double":
                        case "string":
                            console.log("Simple")
                            return simpleValueComponent
                        case "date":
                            return dateComponent
                        // case "datetime":
                        //     return dateTimeComponent
                        case "Drug":
                            console.log("Drug")
                            return drugComponent
                        case "bool":
                        case "Boolean":
                            console.log("Boolean")
                            return booleanComponent
                        case "Enum":
                            console.log("Enum")
                            return enumComponent
                        case "BloodPressure":
                            console.log("BloodPressure")
                            return bloodPressureComponent
                        case "Diuretics":
                            console.log("Diuretics")
                            return diureticsComponent
                        case "Statins":
                            console.log("Statins")
                            return statinsComponent
                        case "Cholesterol":
                            console.log("Cholesterol")
                            return cholesterolComponent
                        case "HeartInsufficiency":
                            console.log("HeartInsufficiency")
                            return heartInsufficiencyComponent
                        case "EmbolicVascularOcclusion":
                            console.log("EmbolicVascularOcclusion")
                            return embolicVascularOcclusionComponent
                        case "dict":
                            console.log("dict")
                            return complexTypeComponent
                        default:
                            console.log("type: " + value["qt_type"])
                            return simpleValueComponent
                    }
                }
                return simpleValueComponent
            }

            property var value: tableRow.value
        }
        
        Component.onCompleted : {
            parent.height = valueLoader.item.height
        }
    }

    Component {
        id: simpleValueComponent
        TableCell {
            editable: tableRow.editable
            text: valueLoader.value["value"] ? valueLoader.value["value"].toString() : translate.tr("k_na")
            Layout.fillWidth: true
            Layout.fillHeight: true
            Component.onCompleted: {
                console.log("SimpleValueComponent: " + valueLoader.value["qt_type"])
                tableRow.height = 50
            }
        }
    }

    Component {
        id: complexTypeComponent
        MultiLineCell {
            value: valueLoader.value // valueLoader.value is a dictionary
            editable: tableRow.editable
            Layout.fillWidth: true
            Component.onCompleted: {
                tableRow.height = Object.keys(valueLoader.value).length * 25 // Adjust as needed
            }
        }
    }

    Component {
        id: enumComponent
        EnumComponent {
            width: parent.width
            value: valueLoader.value
            editable: tableRow.editable
            Layout.fillWidth: true
            Layout.fillHeight: true
            Component.onCompleted: {
                tableRow.height = 50
            }
        }
    }

    Component {
        id: booleanComponent
        Boolean {
            booleanValue: valueLoader.value
            Layout.fillWidth: true
            Component.onCompleted: {
                tableRow.height = 50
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
                tableRow.height = 75
            }
        }
    }

    Component {
        id: dateComponent
        Item {
            TableCell {
                editable: tableRow.editable
                text: valueLoader.value["value"] ? valueLoader.value["value"].toString() : translate.tr("k_no")
                Layout.fillWidth: true
                Component.onCompleted: {
                    tableRow.height = 50
                }
                MouseArea {
                    anchors.fill: parent
                    onClicked: {
                        if (tableRow.editable) {
                            datePicker.open()
                        }
                    }
                }
            }
            Dialog {
                id: datePicker
                modal: true
                contentItem: DatePicker {
                    id: datePickerComponent
                    selectedDate: valueLoader.value["value"] ? new Date(valueLoader.value["value"]) : new Date()
                    onAccepted: {
                        valueLoader.value["value"] = datePickerComponent.selectedDate.toISOString().split('T')[0];
                        datePicker.close();
                    }
                    onRejected: {
                        datePicker.close();
                    }
                }
            }
        }
    }

    Component {
        id: bloodPressureComponent
        GridLayout  {
            rows: 1
            columns: 4
            Layout.fillWidth: true
            Layout.fillHeight: true
            columnSpacing: 15
            Text {
                text: translate.tr("k_systolic")
                font.bold: true
            }
            TextField {
                text: valueLoader.value.dict.systolic.toString()
            }
            Text {
                text: translate.tr("k_diastolic")
                font.bold: true
            }
            TextField {
                text: valueLoader.value.dict.diastolic.toString()
            }
        }
    }

    Component {
        id: diureticsComponent
        DiureticsComponent {
            value: valueLoader.value.dict
            editable: tableRow.editable
            Layout.fillWidth: true
            Layout.fillHeight:true
            Component.onCompleted: {
                tableRow.height = 180
            }
        }
    }

    Component {
        id: statinsComponent
        MultiLineCell {
            value: valueLoader.value // valueLoader.value is a dictionary
            editable: tableRow.editable
            Layout.fillWidth: true
            Component.onCompleted: {
                tableRow.height = Object.keys(valueLoader.value).length * 25 // Adjust as needed
            }
        }
    }

    Component {
        id: cholesterolComponent
        MultiLineCell {
            value: valueLoader.value // valueLoader.value is a dictionary
            editable: tableRow.editable
            Layout.fillWidth: true
            Component.onCompleted: {
                tableRow.height = Object.keys(valueLoader.value).length * 25 // Adjust as needed
            }
        }
    }

    Component {
        id: heartInsufficiencyComponent
        HeartInsufficiency {
            value: valueLoader.value.dict
            Layout.fillWidth: true
            Component.onCompleted: {
                tableRow.height = 150 // Adjust as needed
            }
        }
    }

    Component {
        id: embolicVascularOcclusionComponent
        MultiLineCell {
            value: valueLoader.value // valueLoader.value is a dictionary
            editable: tableRow.editable
            Layout.fillWidth: true
            Component.onCompleted: {
                tableRow.height = Object.keys(valueLoader.value.dict).length * 25 // Adjust as needed
            }
        }
    }
}