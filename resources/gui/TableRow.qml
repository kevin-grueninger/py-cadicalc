import QtQuick 2.15
import QtQuick.Controls 2.15
import QtQuick.Layouts 2.15

Rectangle {
    id: tableRow

    property string name: ""
    property var value: ""
    property color goodColor: "#000000"
    property color badColor: "#FF0000"
    property bool isValid: true
    property string dataType: "text"

    property var validateText: function(text) {
        // Add validation logic for simple types
        return true
    }

    width: parent.width
    height: calculateHeight()
    
    function calculateHeight() {
        // Adjust height based on complex content
        return typeof value === 'object' ? 100 : 50
    }

    function formatComplexData(data) {
        let lines = []
        if (typeof data === 'object') {
            // Handle special medical data types
            if (data.hasOwnProperty('as_value_list')) {
                return [{
                    label: name,
                    text: data.as_value_list().join(", ")
                }]
            }
            
            // Recursively handle nested objects
            for (let key in data) {
                if (typeof data[key] === 'object' && data[key] !== null) {
                    let nestedData = formatComplexData(data[key])
                    lines = lines.concat(nestedData.map(item => ({
                        label: `${key}.${item.label}`,
                        text: item.text
                    })))
                } else {
                    lines.push({
                        label: key,
                        text: data[key]?.toString() || "N/A"
                    })
                }
            }
        }
        return lines
    }

    function validateComplexData(data) {
        // Add validation for complex types
        if (!data) return false
        return true // Add specific validation logic
    }

    RowLayout {
        anchors.fill: parent
        spacing: 5

        TableCell {
            Layout.preferredWidth: parent.width * 0.4
            text: name
            color: tableRow.isValid ? tableRow.goodColor : tableRow.badColor
            editable: false
        }

        Loader {
            id: valueLoader
            Layout.preferredWidth: parent.width * 0.6
            Layout.fillHeight: true

            sourceComponent: {
                if (typeof value === 'object' && !Array.isArray(value)) {
                    return complexTypeComponent
                }
                return simpleValueComponent
            }

            property var value: tableRow.value
        }
    }

    Component {
        id: simpleValueComponent
        TableCell {
            editable: true
            text: valueLoader.value
            color: tableRow.isValid ? tableRow.goodColor : tableRow.badColor
            onEditingFinished: {
                if (tableRow.validateText(text)) {
                    tableRow.isValid = true
                } else {
                    console.log("Validation failed: " + tableRow.name)
                    tableRow.isValid = false
                }
            }
        }
    }

    Component {
        id: complexTypeComponent
        MultiLineCell {
            lines: formatComplexData(valueLoader.value)
            editable: true
            color: tableRow.isValid ? tableRow.goodColor : tableRow.badColor
            onEditingFinished: {
                tableRow.isValid = validateComplexData(valueLoader.value)
            }
        }
    }
}