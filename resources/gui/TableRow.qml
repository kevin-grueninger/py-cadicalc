pragma ComponentBehavior: Bound
import QtQuick 2.15
import QtQuick.Controls 2.15
import QtQuick.Layouts 2.15
// import Cadicalc 1.0


Rectangle {
    id: tableRow

    property string name: ""
    property var value: null
    property bool isValid: true
    property bool editable: true
    property int cellHeight: 50


    border.width: 1
    
    anchors.fill: parent

    RowLayout {
        anchors.fill: parent
        spacing: 5

        Rectangle {
            Layout.preferredWidth: parent.width * 0.4
            Layout.fillHeight: true

            Text {
                text: tableRow.name
                font.bold: true
            }
        }

        Rectangle {
            Layout.fillWidth: true
            Layout.fillHeight: true
            Loader {
            id: valueLoader
            Layout.preferredWidth: parent.width * 0.6
            Layout.fillHeight: true


            

            sourceComponent: getValueType(value)

            function getValueType(value) {
                if (typeof value === "object" && value !== null) {
                    switch (value["qt_type"]) {
                        case "int":
                        case "double":
                        case "string":
                            return simpleValueComponent
                        case "date":
                            return dateComponent
                        // case "datetime":
                        //     return dateTimeComponent
                        case "Drug":
                            return drugComponent
                        case "bool":
                        case "Boolean":
                            return booleanComponent
                        case "Enum":
                            return enumComponent
                        case "BloodPressure":
                            return bloodPressureComponent
                        case "Diuretics":
                            return diureticsComponent
                        case "Statins":
                            return statinsComponent
                        case "Cholesterol":
                            return cholesterolComponent
                        case "HeartInsufficiency":
                            return heartInsufficiencyComponent
                        case "EmbolicVascularOcclusion":
                            return embolicVascularOcclusionComponent
                        case "dict":
                            return complexTypeComponent
                        case "AntiplateletTherapy":
                            return antiplateletTherapyComponent
                        default:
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
    }

    Component {
        id: simpleValueComponent
        TableCell {
            editable: tableRow.editable
            text: valueLoader.value["value"] ? valueLoader.value["value"].toString() : translate.tr("k_na")
            Layout.fillWidth: true
            Layout.fillHeight: true
            Component.onCompleted: {
                tableRow.height = tableRow.cellHeight
            }
        }
    }

    Component {
        id: complexTypeComponent
        MultiLineCell {
            value: valueLoader.value.dict
            editable: tableRow.editable
            Layout.fillWidth: true
            Component.onCompleted: {
                tableRow.height = Object.keys(valueLoader.value.dict).length * 25 // Adjust as needed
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
                tableRow.height = tableRow.cellHeight
            }
        }
    }

    Component {
        id: booleanComponent
        Boolean {
            booleanValue: valueLoader.value
            Layout.fillWidth: true
            Component.onCompleted: {
                tableRow.height = tableRow.cellHeight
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
                tableRow.height = 2 * tableRow.cellHeight
            }
        }
    }

    Component {
        id: dateComponent
        DatePickerToggle {
            selectedDateObject: valueLoader.value
            Layout.fillWidth: true
            Component.onCompleted: {
                tableRow.height = tableRow.cellHeight
            }
        }
    }

    Component {
        id: bloodPressureComponent
        BloodPressure {
            bloodPressure: valueLoader.value.dict
            Layout.fillWidth: true
            Component.onCompleted: {
                tableRow.height = tableRow.cellHeight
            }
        }
    } 

    Component {
        id: diureticsComponent
        Diuretics {
            
            diuretics: valueLoader.value.dict
            editable: tableRow.editable
            Layout.fillWidth: true
            Layout.fillHeight:true
            Component.onCompleted: {
                tableRow.height = 3 * tableRow.cellHeight
            }
        }
    }

    Component {
        id: statinsComponent
        Statins {
            statins: valueLoader.value.dict
            Layout.fillWidth: true
            Component.onCompleted: {
                tableRow.height = 3 * tableRow.cellHeight
            }
        }
    }

    Component {
        id: cholesterolComponent
        Cholesterol {
            cholesterol: valueLoader.value.dict
            Layout.fillWidth: true
            Component.onCompleted: {
                tableRow.height = 2 * tableRow.cellHeight
            }
        }
    }

    Component {
        id: heartInsufficiencyComponent
        HeartInsufficiency {  
            value: valueLoader.value.dict
            Layout.fillWidth: true
            Component.onCompleted: {
                tableRow.height = 5 * tableRow.cellHeight
            }
        }
    }

    Component {
        id: embolicVascularOcclusionComponent
        EmbolicVascularOcclusion {
            embolicVascularOcclusion: valueLoader.value.dict
            Layout.fillWidth: true
            Component.onCompleted: {
                tableRow.height = tableRow.cellHeight
            }
        }
    }

    Component {
        id: antiplateletTherapyComponent
        Grid {
            columns: 2
            Layout.fillWidth: true
            Layout.fillHeight: true
            spacing: 5
            Text {
                text: "Aspirin + Dual Antiplatelet"
                font.bold: true
            }
            TextField {
                Layout.fillWidth: true
                text: valueLoader.value.dict.aspirin_plus_dual_antiplatelet.value
                readOnly: !tableRow.editable
            }
            Text {
                text: "Aspirin + Low Dose DOAC"
                font.bold: true
            }
            TextField {
                Layout.fillWidth: true
                text: valueLoader.value.dict.aspirin_plus_low_dose_doac.value
                readOnly: !tableRow.editable
            }
            Text {
                text: "Aspirin"
                font.bold: true
            }
            TextField {
                Layout.fillWidth: true
                text: valueLoader.value.dict.aspirin.value
                readOnly: !tableRow.editable
            }
            Text {
                text: "Marcumar/Falithrom"
                font.bold: true
            }
            TextField {
                Layout.fillWidth: true
                text: valueLoader.value.dict.marcumar_falithrom.value
                readOnly: !tableRow.editable
            }
            Component.onCompleted: {
                tableRow.height = 5 * tableRow.cellHeight
            }
        }
    }
}
