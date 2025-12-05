import Cadicalc 1.0
import Gui 1.0
import QtQuick 2.15
import QtQuick.Controls 2.15
import QtQuick.Layouts 2.15

Rectangle {
    id: cell

    property var cellData: ({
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

        property var titles: cell.cellData ? Object.keys(cell.cellData) : []
        property var values: {
            if (!cell.cellData) return []
            var values = [];
            for (var val of Object.values(cell.cellData)) {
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
                text: modelData || translate.tr("k_no_name")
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
                property var cellValue: (cell.cellData && cell.cellData[modelData]) ? 
                    (cell.cellData[modelData].dict || cell.cellData[modelData]) : undefined

                Layout.preferredWidth: parent.width * 0.6
                sourceComponent: {
                    if (!cell.cellData || cell.cellData[modelData] === undefined || cell.cellData[modelData] === null) {
                        return textFieldComponent; // Fallback to text field if no data
                    }
                    let unwrappedValue = (cell.cellData && cell.cellData[modelData]) ? 
                        (cell.cellData[modelData].dict || cell.cellData[modelData]) : null;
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
                                "value": cell.cellData[cellRow.modelData],
                                "editable": cell.editable
                            });
                        case "Boolean":
                            return Qt.createComponent("BooleanComponent.qml", cell, {
                                "value": cell.cellData[cellRow.modelData],
                                "editable": cell.editable
                            });
                        case "Enum":
                            return Qt.createComponent("EnumComponent.qml", cell, {
                                "enumValue": cell.cellData[cellRow.modelData],
                                "editable": cell.editable
                            });
                        case "BloodPressure":
                            return Qt.createComponent("BloodPressureComponent.qml", cell, {
                                "value": cell.cellData[cellRow.modelData],
                                "editable": cell.editable
                            });
                        case "Diuretics":
                            return Qt.createComponent("DiureticsComponent.qml", cell, {
                                "value": cell.cellData[cellRow.modelData],
                                "editable": cell.editable
                            });
                        case "Statins":
                            return Qt.createComponent("StatinsComponent.qml", cell, {
                                "value": cell.cellData[cellRow.modelData],
                                "editable": cell.editable
                            });
                        case "Cholesterol":
                            return Qt.createComponent("CholesterolComponent.qml", cell, {
                                "value": cell.cellData[cellRow.modelData],
                                "editable": cell.editable
                            });
                        case "HeartInsufficiency":
                            return Qt.createComponent("HeartInsufficiencyComponent.qml", cell, {
                                "value": cell.cellData[cellRow.modelData],
                                "editable": cell.editable
                            });
                        case "EmbolicVascularOcclusion":
                            return Qt.createComponent("EmbolicVascularOcclusionComponent.qml", cell, {
                                "value": cell.cellData[cellRow.modelData],
                                "editable": cell.editable
                            });
                        default:
                            return textFieldComponent;
                        }
                    }
                    return textFieldComponent;
                } // Connect value changes
                onLoaded: {
                    if (item && item.valueChanged)
                        item.valueChanged.connect(function(changedValue) {
                        cell.valueChanged(cell.cellData);
                    });

                }
                
                Component.onCompleted: {
                    console.log(
                        JSON.stringify(item)   
                    )
                }
                
            }

        }

    }

    Component {
        id: textFieldComponent

        TextField {
            text: cellValue !== undefined ? cellValue.toString() : ""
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
                if (cell.editable && cell.cellData[cellRow.modelData]) {
                    cell.cellData[cellRow.modelData].value = text;
                    cell.valueChanged(cell.cellData);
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
