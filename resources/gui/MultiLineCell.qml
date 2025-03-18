import QtQuick 2.15
import QtQuick.Layouts 2.15
import QtQuick.Controls 2.15
import Cadicalc 1.0
import QtQuick 2.15
import QtQuick.Controls 2.15
import QtQuick.Layouts 2.15

Rectangle {
    id: cell

    property var value: {
    }
    property bool editable: false
    property var onEditingFinished: null

    Layout.fillWidth: true

    GridLayout {
      id: grid
      columns: 2
      anchors.fill: parent
      property var titles: Object.keys(cell.value)
      property var values: {
        var values = []
        for (var val of Object.values(cell.value)) {
          values.push(val["value"])
        }
        return values
      }

        property var titles: Object.keys(cell.value)
        property var values: {
            var values = [];
            for (var val of Object.values(cell.value)) {
                console.log(val + ": " + JSON.stringify(val["value"]));
                values.push(val["value"]);
            }
            return values;
        }

        columns: 2
        anchors.fill: parent

        Repeater {
            model: grid.titles

            Text {
                Layout.preferredWidth: parent.width * 0.4
                text: cellRow.modelData || "No Name"
                font.bold: true
                elide: Text.ElideRight
            }

            Loader {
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
                                "value": cell.value[cellRow.modelData],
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
            }

        }

    }

    Component {
        id: textFieldComponent

        TextField {
            text: value !== undefined ? value.toString() : ""
        }

    }

}
