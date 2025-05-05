import Cadicalc 1.0
import QtQuick 2.15
import QtQuick.Controls 2.15
import QtQuick.Layouts 2.15

ComboBox {
    id: enumComponent

    property var enumValue
    // Property to track the actual selected value independent of translation
    property string storedValue: ""
    // Track the model items independent of display text
    property var valueMap: ({})

    signal valueChanged(var value)

    function sortModel(model) {
        if (model && model.length > 0)
            model.sort(function(a, b) {
                return a.localeCompare(b);
            });
    }

    onModelChanged: {
        if (model && model.length > 0) {
            sortModel(model);
            
            // Rebuild the value map when the model changes
            valueMap = {};
            for (var i = 0; i < model.length; i++) {
                // Store the raw value as key to handle both translated and untranslated values
                valueMap[model[i]] = model[i];
            }
        }
    }
    
    anchors.fill: parent
    model: enumValue && enumValue["variants"] ? enumValue["variants"].concat([translate.tr("k_na")]) : []
    
    Component.onCompleted: {
        // Initialize the stored value from the enum value
        if (enumValue && enumValue["value"] !== undefined && enumValue["value"] !== "") {
            storedValue = enumValue["value"];
        } else {
            storedValue = translate.tr("k_na");
        }
        
        // Set the initial index
        var idx = model.indexOf(storedValue);
        if (idx >= 0) {
            currentIndex = idx;
        } else {
            // Try with spaces replaced by underscores and vice versa
            var altValue = storedValue.indexOf("_") >= 0 ? 
                storedValue.replace(/_/g, " ") : 
                storedValue.replace(/ /g, "_");
                
            idx = model.indexOf(altValue);
            if (idx >= 0) {
                currentIndex = idx;
                storedValue = altValue; // Update stored value to match what's in the model
            } else {
                // Fall back to N/A or first item
                currentIndex = model.indexOf(translate.tr("k_na"));
                if (currentIndex < 0 && model.length > 0)
                    currentIndex = 0;
                
                // Update stored value to match the selection
                if (currentIndex >= 0)
                    storedValue = model[currentIndex];
            }
        }
        
        valueChanged(enumValue);
    }
    
    onCurrentIndexChanged: {
        if (model.length === 0 || currentIndex < 0)
            return;

        // Update stored value when user changes selection
        storedValue = model[currentIndex];
        
        if (enumValue && enumValue.value !== undefined)
            enumValue["value"] = storedValue;
        else if (enumValue)
            enumValue["value"] = storedValue;
            
        valueChanged(enumValue);
    }

    Connections {
        function onLanguageChanged() {
            // Store selected value before model change
            var previousValue = storedValue;
            
            // Update model with new translations
            if (enumValue && enumValue["variants"])
                model = enumValue["variants"].concat([translate.tr("k_na")]);
            else
                model = [];
                
            // Try multiple approaches to restore the previous selection
            var newIndex = -1;
            
            // 1. Try exact match
            newIndex = model.indexOf(previousValue);
            
            // 2. Try with spaces/underscores replaced
            if (newIndex < 0) {
                var altValue = previousValue.indexOf("_") >= 0 ? 
                    previousValue.replace(/_/g, " ") : 
                    previousValue.replace(/ /g, "_");
                newIndex = model.indexOf(altValue);
            }
            
            // 3. Special case for N/A
            if (newIndex < 0) {
                if (previousValue === translate.tr("k_na", "en") || 
                    previousValue === translate.tr("k_na", "de")) {
                    newIndex = model.indexOf(translate.tr("k_na"));
                }
            }
            
            // Set index if found, otherwise use first item
            if (newIndex >= 0) {
                currentIndex = newIndex;
                // Update stored value to match the new model
                storedValue = model[currentIndex];
            } else if (model.length > 0) {
                currentIndex = 0;
                storedValue = model[0];
            }
        }

        target: translate
    }
}
