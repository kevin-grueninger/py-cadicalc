pragma ComponentBehavior: Bound

import QtQuick 2.15
import QtQuick.Layouts 2.15
import QtQuick.Controls 2.15
import Cadicalc 1.0

Rectangle {
    id: cell

    property var value: {}
    property bool editable: false
    property var onEditingFinished: null

    function flatten_dict_to_list(data) {
        var result = {}
        for (var key in data) {
            if (typeof data[key] === "object") {
                var sub_result = flatten_dict_to_list(data[key])
                for (var sub_key in sub_result) {
                    result[key + "." + sub_key] = sub_result[sub_key]
                }
            } else {
                result[key] = data[key]
            }
        }
        return result
    }

    function var_is_object(value) {
        return typeof value === 'object' && !Array.isArray(value) && value !== null
    }

    border.color: "#000000"
    border.width: 1

    ScrollView {
        id: scrollView
        anchors.fill: parent
        anchors.margins: 5
        clip: true

        ColumnLayout {
            id: columnLayout
            width: scrollView.width
            spacing: 5

            Repeater {
                id: cellRepeater
                model: Object.keys(cell.value)

                delegate: Item {
                    required property var modelData
                    id: cellRow
                    width: columnLayout.width
                    implicitHeight: rowLayout.implicitHeight

                    RowLayout {
                        id: rowLayout
                        width: parent.width
                        spacing: 10
                        Text {
                            Layout.preferredWidth: parent.width * 0.4
                            text: cellRow.modelData || "No Name"
                            font.bold: true
                            elide: Text.ElideRight
                        }
                        Loader {
                            Layout.preferredWidth: parent.width * 0.6
                            sourceComponent: {
                                let unwrappedValue = cell.value[modelData].dict || cell.value[modelData];
                                if (typeof unwrappedValue === "object" && unwrappedValue !== null) {
                                    switch (unwrappedValue["qt_type"]) {
                                        case "int":
                                        case "double":
                                        case "bool":
                                        case "string":
                                            return textFieldComponent
                                        case "date":
                                            return dateComponent
                                        case "Drug":
                                            return Qt.createComponent("DrugComponent.qml", cell, { value: cell.value[cellRow.modelData], editable: cell.editable })
                                        case "Boolean":
                                            return Qt.createComponent("BooleanComponent.qml", cell, { value: cell.value[cellRow.modelData], editable: cell.editable })
                                        case "Enum":
                                            return Qt.createComponent("EnumComponent.qml", cell, { value: cell.value[cellRow.modelData], editable: cell.editable })
                                        case "BloodPressure":
                                            return Qt.createComponent("BloodPressureComponent.qml", cell, { value: cell.value[cellRow.modelData], editable: cell.editable })
                                        case "Diuretics":
                                            return Qt.createComponent("DiureticsComponent.qml", cell, { value: cell.value[cellRow.modelData], editable: cell.editable })
                                        case "Statins":
                                            return Qt.createComponent("StatinsComponent.qml", cell, { value: cell.value[cellRow.modelData], editable: cell.editable })
                                        case "Cholesterol":
                                            return Qt.createComponent("CholesterolComponent.qml", cell, { value: cell.value[cellRow.modelData], editable: cell.editable })
                                        case "HeartInsufficiency":
                                            return Qt.createComponent("HeartInsufficiencyComponent.qml", cell, { value: cell.value[cellRow.modelData], editable: cell.editable })
                                        case "EmbolicVascularOcclusion":
                                            return Qt.createComponent("EmbolicVascularOcclusionComponent.qml", cell, { value: cell.value[cellRow.modelData], editable: cell.editable })
                                        default:
                                            return textFieldComponent
                                    }
                                }
                                return textFieldComponent
                            }
                            property var value: cell.value[modelData].dict || cell.value[modelData]
                        }
                    }
                }
            }
        }
    }

    Component {
        id: textFieldComponent
        TextField {
            text: value !== undefined ? value.toString() : ""
        }
    }

    Component {
        id: dateComponent
        TextField {
            text: value !== undefined ? value.toString() : ""
        }
    }
}