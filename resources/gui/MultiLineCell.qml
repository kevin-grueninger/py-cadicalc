import Cadicalc 1.0
import Gui 1.0
import QtQuick 2.15
import QtQuick.Controls 2.15
import QtQuick.Layouts 2.15

Rectangle {
    id: cell

    property var value: ({
    })
    property bool editable: false
    property var onEditingFinished: null

    signal valueChanged(var value)

    Layout.fillWidth: true
    color: Style.table.backgroundColor
    border.color: Style.table.borderColor
    border.width: Style.borderWidth
    radius: Style.borderRadius

    GridLayout {
        id: grid

        property var titles: Object.keys(cell.value)
        property var values: {
            var values = [];
            for (var val of Object.values(cell.value)) {
                values.push(val["value"]);
            }
            return values;
        }

        columns: 2
        anchors.fill: parent
        anchors.margins: Style.smallPadding
        rowSpacing: Style.smallMargin
        columnSpacing: Style.defaultMargin

        Repeater {
            model: grid.titles

            Text {
                Layout.preferredWidth: parent.width * 0.4
                text: modelData || "No Name"
                color: Style.textColor
                elide: Text.ElideRight

                font {
                    family: Style.fontFamily
                    pixelSize: Style.fontSizeDefault
                    bold: true
                }

            }

            Loader {
                id: cellRow

                property var modelData: parent.modelData
                property var value: cell.value[modelData].dict || cell.value[modelData]

                Layout.preferredWidth: parent.width * 0.6
                sourceComponent: {
                    let unwrappedValue = cell.value[modelData].dict || cell.value[modelData];
                    if (typeof unwrappedValue === "object" && unwrappedValue !== null) {
                        switch (unwrappedValue["qt_type"]) {
                        case "int":
                        case "double":
                        case "bool":
                        case "string":
                            return textFieldComponent;
                        case "date":
                            return dateComponent;
                        case "Drug":
                            return Qt.createComponent("DrugComponent.qml", cell, {
                                "value": cell.value[cellRow.modelData],
                                "editable": cell.editable
                            });
                        case "Boolean":
                            return Qt.createComponent("BooleanComponent.qml", cell, {
                                "value": cell.value[cellRow.modelData],
                                "editable": cell.editable
                            });
                        case "Enum":
                            return Qt.createComponent("EnumComponent.qml", cell, {
                                "enumValue": cell.value[cellRow.modelData],
                                "editable": cell.editable
                            });
                        case "BloodPressure":
                            return Qt.createComponent("BloodPressureComponent.qml", cell, {
                                "value": cell.value[cellRow.modelData],
                                "editable": cell.editable
                            });
                        case "Diuretics":
                            return Qt.createComponent("DiureticsComponent.qml", cell, {
                                "value": cell.value[cellRow.modelData],
                                "editable": cell.editable
                            });
                        case "Statins":
                            return Qt.createComponent("StatinsComponent.qml", cell, {
                                "value": cell.value[cellRow.modelData],
                                "editable": cell.editable
                            });
                        case "Cholesterol":
                            return Qt.createComponent("CholesterolComponent.qml", cell, {
                                "value": cell.value[cellRow.modelData],
                                "editable": cell.editable
                            });
                        case "HeartInsufficiency":
                            return Qt.createComponent("HeartInsufficiencyComponent.qml", cell, {
                                "value": cell.value[cellRow.modelData],
                                "editable": cell.editable
                            });
                        case "EmbolicVascularOcclusion":
                            return Qt.createComponent("EmbolicVascularOcclusionComponent.qml", cell, {
                                "value": cell.value[cellRow.modelData],
                                "editable": cell.editable
                            });
                        default:
                            return textFieldComponent;
                        }
                    }
                    return textFieldComponent;
                }
                // Connect value changes
                onLoaded: {
                    if (item && item.valueChanged)
                        item.valueChanged.connect(function(changedValue) {
                        cell.valueChanged(cell.value);
                    });

                }
            }

        }

    }

    Component {
        id: textFieldComponent

        TextField {
            text: value !== undefined ? value.toString() : ""
            color: cell.editable ? Style.textField.textColor : Style.textField.textColorDisabled
            // Placeholder text styling
            placeholderTextColor: Style.textField.placeholderColor
            // Selection color
            selectionColor: Style.textField.selectionColor
            // Add padding
            leftPadding: Style.defaultPadding
            rightPadding: Style.defaultPadding
            readOnly: !cell.editable
            onEditingFinished: {
                if (cell.editable && cell.value[cellRow.modelData]) {
                    cell.value[cellRow.modelData].value = text;
                    cell.valueChanged(cell.value);
                }
            }

            font {
                family: Style.fontFamily
                pixelSize: Style.fontSizeDefault
            }

            background: Rectangle {
                color: {
                    if (!parent.enabled)
                        return Style.textField.backgroundColorDisabled;
                    else if (parent.pressed)
                        return Style.textField.backgroundColorPressed;
                    else
                        return Style.textField.backgroundColor;
                }
                radius: Style.textField.borderRadius

                border {
                    width: Style.textField.borderWidth
                    color: {
                        if (!parent.enabled)
                            return Style.textField.borderColorDisabled;
                        else if (parent.activeFocus)
                            return Style.textField.borderColorFocus;
                        else if (parent.hovered)
                            return Style.textField.borderColorHover;
                        else
                            return Style.textField.borderColor;
                    }
                }

            }

        }

    }

}
