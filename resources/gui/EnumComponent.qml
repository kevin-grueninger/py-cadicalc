import Gui 1.0
import QtQuick 2.15
import QtQuick.Controls 2.15
import QtQuick.Layouts 2.15

Rectangle {
    id: enumWrapper

    property var enumValue
    property string storedValue: ""
    property var valueMap: ({
    })

    signal valueChanged(var value)

    function sortModel(model) {
        if (model && model.length > 0)
            model.sort(function(a, b) {
            return a.localeCompare(b);
        });

    }

    implicitHeight: Math.max(Style.minChildHeight, enumComponent.implicitHeight + 2 * Style.smallMargin)
    color: Style.panel.backgroundColor
    border.color: Style.panel.borderColor
    border.width: Style.panel.borderWidth
    radius: Style.panel.borderRadius
    Component.onCompleted: {
        // Initialize the stored value from the enum value
        if (enumValue && enumValue["value"] !== undefined && enumValue["value"] !== null && enumValue["value"] !== "")
            storedValue = enumValue["value"];
        else
            storedValue = translate.tr("k_na");
        // Set the initial index
        var idx = enumComponent.model.indexOf(storedValue);
        if (idx >= 0) {
            enumComponent.currentIndex = idx;
        } else {
            // Try with spaces replaced by underscores and vice versa
            var altValue = storedValue.indexOf("_") >= 0 ? storedValue.replace(/_/g, " ") : storedValue.replace(/ /g, "_");
            idx = enumComponent.model.indexOf(altValue);
            if (idx >= 0) {
                enumComponent.currentIndex = idx;
                storedValue = altValue; // Update stored value to match what's in the model
            } else {
                // Fall back to N/A or first item
                enumComponent.currentIndex = enumComponent.model.indexOf(translate.tr("k_na"));
                if (enumComponent.currentIndex < 0 && enumComponent.model.length > 0)
                    enumComponent.currentIndex = 0;

                // Update stored value to match the selection
                if (enumComponent.currentIndex >= 0)
                    storedValue = enumComponent.model[enumComponent.currentIndex];

            }
        }
        valueChanged(enumValue);
    }
    onEnumValueChanged: {
        // Defensive: always deep copy the enumValue to force QML change detection
        var newEnumValue = JSON.parse(JSON.stringify(enumValue));
        // Update the ComboBox model and selection when enumValue changes
        if (newEnumValue && newEnumValue["variants"])
            enumComponent.model = newEnumValue["variants"].concat([translate.tr("k_na")]);
        else
            enumComponent.model = [];
        // Set the stored value and ComboBox index
        if (newEnumValue && newEnumValue["value"] !== undefined && newEnumValue["value"] !== null && newEnumValue["value"] !== "")
            storedValue = newEnumValue["value"];
        else
            storedValue = translate.tr("k_na");
        var idx = enumComponent.model.indexOf(storedValue);
        if (idx >= 0) {
            enumComponent.currentIndex = idx;
        } else {
            // Try with spaces replaced by underscores and vice versa
            var altValue = storedValue.indexOf("_") >= 0 ? storedValue.replace(/_/g, " ") : storedValue.replace(/ /g, "_");
            idx = enumComponent.model.indexOf(altValue);
            if (idx >= 0) {
                enumComponent.currentIndex = idx;
                storedValue = altValue;
            } else {
                enumComponent.currentIndex = enumComponent.model.indexOf(translate.tr("k_na"));
                if (enumComponent.currentIndex < 0 && enumComponent.model.length > 0)
                    enumComponent.currentIndex = 0;

                if (enumComponent.currentIndex >= 0)
                    storedValue = enumComponent.model[enumComponent.currentIndex];

            }
        }
        valueChanged(newEnumValue);
    }

    CComboBox {
        id: enumComponent

        objectName: "enumComponent"
        anchors.fill: parent
        anchors.margins: Style.smallMargin
        model: enumValue && enumValue["variants"] ? enumValue["variants"].concat([translate.tr("k_na")]) : []
        font.family: Style.fontFamily
        font.pixelSize: Style.fontSizeDefault
        onModelChanged: {
            if (model && model.length > 0) {
                sortModel(model);
                // Rebuild the value map when the model changes
                valueMap = {
                };
                for (var i = 0; i < model.length; i++) {
                    valueMap[model[i]] = model[i];
                }
            }
        }
        onCurrentIndexChanged: {
            if (model.length === 0 || currentIndex < 0)
                return ;

            // Update stored value when user changes selection
            storedValue = model[currentIndex];
            
            // Check if user selected "N/A" - treat as null for Optional enum types
            if (storedValue === translate.tr("k_na")) {
                if (enumValue)
                    enumValue["value"] = null;
            } else {
                if (enumValue && enumValue.value !== undefined)
                    enumValue["value"] = storedValue;
                else if (enumValue)
                    enumValue["value"] = storedValue;
            }
            
            // Ensure the enumValue has the correct qt_type
            if (enumValue)
                enumValue.qt_type = "Enum";

            valueChanged(enumValue);
        }

        // Style customization
        contentItem: Text {
            leftPadding: Style.smallPadding
            text: enumComponent.displayText
            font: enumComponent.font
            color: Style.comboBox.textColor
            verticalAlignment: Text.AlignVCenter
            elide: Text.ElideRight
        }

        indicator: Canvas {
            id: canvas

            x: enumComponent.width - width - Style.smallPadding
            y: enumComponent.height / 2 - height / 2
            width: 12
            height: 8
            contextType: "2d"
            onPaint: {
                context.reset();
                context.moveTo(0, 0);
                context.lineTo(width, 0);
                context.lineTo(width / 2, height);
                context.closePath();
                context.fillStyle = enumComponent.enabled ? Style.comboBox.arrowColor : Style.comboBox.arrowColorDisabled;
                context.fill();
            }

            Connections {
                function onPressedChanged() {
                    canvas.requestPaint();
                }

                target: enumComponent
            }

        }

        // Fix binding loop by using a custom background with fixed properties
        background: Rectangle {
            color: {
                if (!enumComponent.enabled)
                    return Style.comboBox.backgroundColorDisabled;
                else if (enumComponent.pressed)
                    return Style.comboBox.backgroundColorPressed;
                else
                    return Style.comboBox.backgroundColor;
            }
            border.color: {
                if (!enumComponent.enabled)
                    return Style.comboBox.borderColorDisabled;
                else if (enumComponent.pressed)
                    return Style.comboBox.borderColorFocus;
                else if (enumComponent.hovered)
                    return Style.comboBox.borderColorHover;
                else
                    return Style.comboBox.borderColor;
            }
            border.width: Style.comboBox.borderWidth
            radius: Style.comboBox.borderRadius
            // Don't bind to combobox width/height to avoid binding loop
            anchors.fill: parent
        }

        // Style the popup
        popup: Popup {
            y: enumComponent.height
            width: enumComponent.width
            implicitHeight: contentItem.implicitHeight
            padding: 1

            contentItem: ListView {
                clip: true
                implicitHeight: Math.min(contentHeight, Style.comboBox.dropdownMaxHeight)
                model: enumComponent.popup.visible ? enumComponent.delegateModel : null
                currentIndex: enumComponent.highlightedIndex

                ScrollIndicator.vertical: ScrollIndicator {
                }

            }

            background: Rectangle {
                color: Style.backgroundColor
                border.color: Style.borderColor
                border.width: Style.borderWidth
                radius: Style.borderRadius
            }

        }

    }

    Connections {
        function onLanguageChanged() {
            // Store selected value before model change
            var previousValue = storedValue;
            // Update model with new translations
            if (enumValue && enumValue["variants"])
                enumComponent.model = enumValue["variants"].concat([translate.tr("k_na")]);
            else
                enumComponent.model = [];
            // Try multiple approaches to restore the previous selection
            var newIndex = -1;
            // 1. Try exact match
            newIndex = enumComponent.model.indexOf(previousValue);
            // 2. Try with spaces/underscores replaced
            if (newIndex < 0) {
                var altValue = previousValue.indexOf("_") >= 0 ? previousValue.replace(/_/g, " ") : previousValue.replace(/ /g, "_");
                newIndex = enumComponent.model.indexOf(altValue);
            }
            // 3. Special case for N/A
            if (newIndex < 0) {
                if (previousValue === translate.tr("k_na", "en") || previousValue === translate.tr("k_na", "de"))
                    newIndex = enumComponent.model.indexOf(translate.tr("k_na"));

            }
            // Set index if found, otherwise use first item
            if (newIndex >= 0) {
                enumComponent.currentIndex = newIndex;
                // Update stored value to match the new model
                storedValue = enumComponent.model[enumComponent.currentIndex];
            } else if (enumComponent.model.length > 0) {
                enumComponent.currentIndex = 0;
                storedValue = enumComponent.model[0];
            }
        }

        target: translate
    }

}
