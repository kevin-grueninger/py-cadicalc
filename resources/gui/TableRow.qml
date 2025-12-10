import "Base"
import Cadicalc 1.0
import Gui 1.0
import QtQuick 2.15
import QtQuick.Controls 2.15
import QtQuick.Layouts 2.15

Rectangle {
    id: tableRow

    property string name: ""
    property var value: null
    property bool isValid: true
    property bool editable: true
    property string errorMessage: ""
    property string unit: getUnitForField(name)  // Auto-lookup unit from field name

    // Get unit for a field based on its name (translation key)
    function getUnitForField(fieldName) {
        // Remove k_ prefix if present
        var cleanName = fieldName.startsWith("k_") ? fieldName.substring(2) : fieldName;
        cleanName = cleanName.toLowerCase();
        
        // Unit mappings for common medical parameters
        var unitMap = {
            // Lab values
            "sodium": "mmol/L",
            "creatinine": "µmol/L",
            "egfr": "mL/min/1.73m²",
            "cystatin_c": "mg/L",
            "gdf_15": "ng/L",
            "total_bilirubin": "mg/dL",
            "alt": "U/L",
            "ast": "U/L",
            "troponin_t_hs_ctnt": "pg/mL",
            "nt_probnp": "ng/L",
            "st2": "ng/mL",
            "hs_crp": "mg/dL",
            "hemoglobin": "g/dL",
            
            // Vitals and measurements
            "height": "cm",
            "weight": "kg",
            "bmi": "kg/m²",
            "lvef": "%",
            "age": "years",
            
            // Medications
            "ezetimibe": "mg/d",
            
            // Time
            "time_since_first_event": "months"
        };
        
        // Check for exact match
        if (unitMap[cleanName])
            return unitMap[cleanName];
        
        // Check for partial matches
        for (var key in unitMap) {
            if (cleanName.includes(key))
                return unitMap[key];
        }
        
        return "";
    }

    signal tableRowChanged(var value)
    signal validationError(var errorReport)

    // Show validation error message
    function showValidationError(errorReport) {
        isValid = false;
        errorMessage = errorReport.errorMessage || "Validation error";
        validationError(errorReport);
    }

    // Reset validation state
    function resetValidation() {
        isValid = true;
        errorMessage = "";
    }

    Layout.fillWidth: true
    implicitHeight: Math.max(valueLoader.trackedItemImplicitHeight + (2 * Style.defaultPadding), 50) + (errorText.visible ? errorText.height + Style.smallMargin : 0)
    anchors.margins: Style.defaultPadding
    // Border color changes based on validation state
    color: "transparent"
    border.color: isValid ? "transparent" : Style.borderColorError
    border.width: isValid ? 0 : 2
    radius: Style.borderRadius

    // Error message display
    Text {
        id: errorText

        anchors.left: parent.left
        anchors.right: parent.right
        anchors.bottom: parent.bottom
        anchors.margins: Style.smallMargin
        text: errorMessage
        color: Style.textColorError || "#FF0000"
        font.family: Style.fontFamily
        font.pixelSize: Style.fontSizeSmall || (Style.fontSizeDefault - 2)
        visible: !isValid && errorMessage !== ""
        wrapMode: Text.WordWrap
    }

    Loader {
        id: valueLoader

        property var value: tableRow.value
        property real trackedItemImplicitHeight: 0

        function getValueType(value) {
            if (typeof value === "object" && value !== null) {
                var _type = value["qt_type"];
                if (_type === undefined)
                    return simpleValueComponent;

                switch (value["qt_type"]) {
                case "int":
                case "double":
                    return numberComponent;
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

        width: parent.width
        anchors.left: parent.left
        anchors.right: parent.right
        anchors.top: parent.top
        anchors.bottom: parent.bottom
        anchors.margins: Style.defaultPadding
        onItemChanged: {
            if (item)
                trackedItemImplicitHeight = item.implicitHeight;
            else
                trackedItemImplicitHeight = 0;
        }
        sourceComponent: getValueType(value)

        Connections {
            function onImplicitHeightChanged() {
                if (valueLoader.item)
                    valueLoader.trackedItemImplicitHeight = valueLoader.item.implicitHeight;

            }

            target: valueLoader.item
        }

    }

    Component {
        id: simpleValueComponent

        Rectangle {
            id: fieldRect

            width: parent.width
            color: Style.fieldBackgroundColor
            border.color: tableRow.isValid ? Style.borderColor : Style.borderColorError
            border.width: Style.borderWidth
            radius: Style.borderRadius
            implicitHeight: Math.max(tableCell.implicitHeight + (2 * Style.defaultPadding), 50)

            TableCell {
                id: tableCell

                anchors.fill: parent
                anchors.margins: Style.defaultPadding
                editable: tableRow.editable
                text: valueLoader.value["value"] ? valueLoader.value["value"].toString() : translate.tr("k_na")
                border.width: 0
                onValueChanged: {
                    valueLoader.value["value"] = text;
                    tableRowChanged(valueLoader.value);
                }
            }

        }

    }

    Component {
        id: stringComponent

        Rectangle {
            id: stringFieldRect

            width: parent.width
            color: Style.fieldBackgroundColor
            border.color: Style.borderColor
            border.width: Style.borderWidth
            radius: Style.borderRadius
            implicitHeight: Math.max(textInput.implicitHeight + (2 * Style.defaultPadding), 50)

            TextInput {
                id: textInput

                anchors.fill: parent
                anchors.margins: Style.defaultPadding
                text: valueLoader.value["value"] ? valueLoader.value["value"].toString() : translate.tr("k_na")
                font.family: Style.fontFamily
                font.pixelSize: Style.fontSizeDefault
                readOnly: !tableRow.editable
                verticalAlignment: TextInput.AlignVCenter
                onEditingFinished: {
                    valueLoader.value["value"] = text;
                    tableRowChanged(valueLoader.value);
                }
            }

        }

    }

    Component {
        id: complexTypeComponent

        ColumnLayout {
            anchors.fill: parent
            spacing: Style.smallMargin || 5

            Repeater {
                model: Object.keys(valueLoader.value.dict || {})

                RowLayout {
                    Layout.fillWidth: true
                    spacing: Style.defaultPadding

                    Text {
                        id: labelText

                        Layout.preferredWidth: parent.width * 0.4
                        text: modelData || translate.tr("k_no_name")
                        color: Style.textColor
                        font.family: Style.fontFamily
                        font.pixelSize: Style.fontSizeDefault
                        elide: Text.ElideRight
                        verticalAlignment: Text.AlignVCenter
                    }

                    Loader {
                        id: itemLoader

                        property var modelKey: modelData
                        property var itemValue: valueLoader.value.dict[modelKey]

                        Layout.preferredWidth: parent.width * 0.6
                        Layout.fillWidth: true
                        sourceComponent: valueLoader.getValueType(itemValue)

                        onLoaded: {
                            // Connect value changes from the loaded component
                            if (item) {
                                // Different components use different signal names
                                if (item.hasOwnProperty("valueChanged")) {
                                    item.valueChanged.connect(function() {
                                        valueLoader.value.dict[modelKey] = itemValue;
                                        tableRowChanged(valueLoader.value);
                                    });
                                } else if (item.hasOwnProperty("valueEdited")) {
                                    item.valueEdited.connect(function(newValue) {
                                        itemValue.value = newValue;
                                        valueLoader.value.dict[modelKey] = itemValue;
                                        tableRowChanged(valueLoader.value);
                                    });
                                }
                            }
                        }
                    }
                }
            }
        }
    }

    Component {
        id: enumComponent

        EnumComponent {
            anchors.fill: parent
            enumValue: valueLoader.value
            onValueChanged: tableRowChanged(enumValue)
        }

    }

    Component {
        id: booleanComponent

        Boolean {
            booleanValue: valueLoader.value && valueLoader.value.value !== undefined ? valueLoader.value.value : null
            onValueChanged: {
                if (valueLoader.value) {
                    valueLoader.value.value = booleanValue;
                    valueLoader.value.qt_type = "bool";
                    tableRowChanged(valueLoader.value);
                }
            }
        }

    }

    Component {
        id: drugComponent

        ContentRect {
            DrugCell {
                drug: valueLoader.value.dict
                onValueChanged: {
                    valueLoader.value.dict = drug;
                    tableRowChanged(valueLoader.value);
                }
            }

        }

    }

    Component {
        id: dateComponent

        DatePickerToggle {
            selectedDateObject: valueLoader.value.value
            onValueChanged: {
                valueLoader.value.value = selectedDateObject;
                tableRowChanged(valueLoader.value);
            }
        }

    }

    Component {
        id: bloodPressureComponent

        BloodPressure {
            bloodPressure: valueLoader.value.dict
            onValueChanged: {
                valueLoader.value.dict = bloodPressure;
                tableRowChanged(valueLoader.value);
            }
        }

    }

    Component {
        id: diureticsComponent

        Diuretics {
            diuretics: valueLoader.value.dict
            onValueChanged: {
                valueLoader.value.dict = diuretics;
                tableRowChanged(valueLoader.value);
            }
        }

    }

    Component {
        id: statinsComponent

        Statins {
            statins: valueLoader.value.dict
            onValueChanged: {
                valueLoader.value.dict = statins;
                tableRowChanged(valueLoader.value);
            }
        }

    }

    Component {
        id: cholesterolComponent

        Cholesterol {
            cholesterol: valueLoader.value.dict
            onValueChanged: {
                valueLoader.value.dict = cholesterol;
                tableRowChanged(valueLoader.value);
            }
        }

    }

    Component {
        id: heartInsufficiencyComponent

        HeartInsufficiency {
            dict: valueLoader.value.dict
            onValueChanged: {
                valueLoader.value.dict = dict;
                tableRowChanged(valueLoader.value);
            }
        }

    }

    Component {
        id: embolicVascularOcclusionComponent

        EmbolicVascularOcclusion {
            embolicVascularOcclusion: valueLoader.value.dict
            onValueChanged: {
                valueLoader.value.dict = embolicVascularOcclusion;
                tableRowChanged(valueLoader.value);
            }
        }

    }

    Component {
        id: antiplateletTherapyComponent

        AntiplateletTherapy {
            dict: valueLoader.value.dict
            onValueChanged: {
                valueLoader.value.dict = dict;
                tableRowChanged(valueLoader.value);
            }
        }

    }

    // Add the numberComponent
    Component {
        id: numberComponent

        RowLayout {
            spacing: Style.smallMargin

            NumberComponent {
                Layout.fillWidth: true
                Layout.fillHeight: true
                value: valueLoader.value["value"] !== null ? valueLoader.value["value"] : null
                editable: tableRow.editable
                // Configure based on the type
                decimalPlaces: valueLoader.value["qt_type"] === "double" ? 2 : 0
                onValueEdited: function(numValue) {
                    valueLoader.value["value"] = numValue;
                    tableRowChanged(valueLoader.value);
                }
            }

            Text {
                visible: tableRow.unit !== ""
                text: tableRow.unit
                color: Style.textColor
                font.family: Style.fontFamily
                font.pixelSize: Style.fontSizeDefault
                Layout.preferredWidth: visible ? implicitWidth : 0
                Layout.alignment: Qt.AlignVCenter
            }
        }

    }

}
