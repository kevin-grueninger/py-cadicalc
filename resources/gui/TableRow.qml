pragma ComponentBehavior: Bound
import QtQuick 2.15
import QtQuick.Layouts 2.15

Rectangle {
    id: tableRow

    property string name: ""
    property var value: null
    property string type: "Simple"
    property bool isValid: true
    
    property bool editable: true
    

    function validateText(text) {
        // Add validation logic for simple types
        return true
    }

    width: parent.width

    function validateComplexData(argument) {
        // Add validation logic for complex types
        return true
    }

    RowLayout {
        anchors.fill: parent
        spacing: 5

        TableCell {
            Layout.preferredWidth: parent.width * 0.4
            text: tableRow.name
            editable: false
            fontBold: true
        }

        Loader {
            id: valueLoader
            Layout.preferredWidth: parent.width * 0.6
            Layout.fillHeight: true

            sourceComponent: {
                if (tableRow.type === "Dict") {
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
            editable: tableRow.editable
            text: valueLoader.value ? valueLoader.value : translate.tr("k_no")
            Component.onCompleted: {
                tableRow.height = 50
            }
        }
    }

    Component {
        id: complexTypeComponent
        MultiLineCell {
            value: valueLoader.value // valueLoader.value is a dictionary
            editable: tableRow.editable
            onEditingFinished: {
                tableRow.isValid = tableRow.validateComplexData(valueLoader.value)
            }
            Component.onCompleted: {
                tableRow.height = Object.keys(valueLoader.value).length * 25 // Adjust as needed
            }
        }
    }
}