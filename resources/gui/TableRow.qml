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
                Layout.fillWidth: true
                Layout.fillHeight: true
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
                            case "string":
                                return simpleValueComponent;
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
                tableRow.height = 50;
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
                tableRow.height = Object.keys(valueLoader.value.dict).length * 25;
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
                tableRow.height = 75;
            }
        }

    }

    Component {
        id: dateComponent

        DatePickerToggle {
            selectedDateObject: valueLoader.value
            Layout.fillWidth: true
            Layout.fillHeight: true

            onDatePickerToggled: {
                tableRow.height = showDatePicker ? 250 : 50;
            }

        }

    }

    Component {
        id: bloodPressureComponent

        BloodPressure {
            bloodPressure: valueLoader.value.dict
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
                tableRow.height = 150;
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
                tableRow.height = 225;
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

        Grid {
            columns: 2
            Layout.fillWidth: true
            Layout.fillHeight: true
            spacing: 5
            Component.onCompleted: {
                tableRow.height = 100;
            }

            Text {
                text: translate.phrase("k_p_aspirin_dual_antiplatelet")
                font.bold: true
            }

            TextField {
                Layout.fillWidth: true
                text: valueLoader.value.dict.aspirin_plus_dual_antiplatelet.value
                readOnly: !tableRow.editable
            }

            Text {
                text: translate.phrase("k_p_aspirin_low_dose_doac")
                font.bold: true
            }

            TextField {
                Layout.fillWidth: true
                text: valueLoader.value.dict.aspirin_plus_low_dose_doac.value
                readOnly: !tableRow.editable
            }

            Text {
                text: translate.phrase("k_p_aspiring")
                font.bold: true
            }

            TextField {
                Layout.fillWidth: true
                text: valueLoader.value.dict.aspirin.value
                readOnly: !tableRow.editable
            }

            Text {
                text: translate.phrase("k_p_marcumar_falithrom")
                font.bold: true
            }

            TextField {
                Layout.fillWidth: true
                text: valueLoader.value.dict.marcumar_falithrom.value
                readOnly: !tableRow.editable
            }
        }

    }

}
