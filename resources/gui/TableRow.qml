pragma ComponentBehavior: Bound
import QtQuick 2.15
import QtQuick.Controls 2.15
import QtQuick.Layouts 2.15

Rectangle {
    id: tableRow

    property string name: ""
    property var value: null
    property color goodColor: "#000000"
    property color badColor: "#FF0000"
    property bool isValid: true

    function validateText(text) {
        // Add validation logic for simple types
        return true
    }

    width: parent.width
    height: calculateHeight()
    
    function calculateHeight() {
        // Adjust height based on complex content
        return data.fieldType === "Dict" ? 100 : 50
    }

    function formatComplexData(data) {
        // Format complex data for display
        return []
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
                console.log("Value type: " + typeof value)
                if (typeof value === 'object' && !Array.isArray(value)) {
                    return complexTypeComponent
                }
                return simpleValueComponent
            }

            property var value: tableRow.data
        }
    }

    Component {
        id: simpleValueComponent
        TableCell {
            editable: true
            text: valueLoader.value.toString()
            color: tableRow.isValid ? tableRow.goodColor : tableRow.badColor
            onEditingFinished: {}
            
            Component.onCompleted: {
                
                console.log("Simple value: " + typeof valueLoader.data.value,)
                
            }
            
        }
    }

    Component {
        id: complexTypeComponent
        MultiLineCell {
            lines: tableRow.formatComplexData(valueLoader.value)
            editable: true
            color: tableRow.isValid ? tableRow.goodColor : tableRow.badColor
            onEditingFinished: {
                tableRow.isValid = tableRow.validateComplexData(valueLoader.value)
            }
        }
    }
}