import QtQuick 2.15
import QtQuick.Controls 2.15
import QtQuick.Layouts 2.15

Rectangle {
    id: tableRow

    property string name: ""
    property var data: undefined
    property color goodColor: "#18000000"
    property color badColor: "#FF0000"
    property bool isValid: true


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
                if (tableRow.data.fieldType === "Dict") {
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
            text: tableRow.data.value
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
            lines: formatComplexData(valueLoader.value.data)
            editable: true
            color: tableRow.isValid ? tableRow.goodColor : tableRow.badColor
            onEditingFinished: {
                tableRow.isValid = validateComplexData(valueLoader.value)
            }
        }
    }
}