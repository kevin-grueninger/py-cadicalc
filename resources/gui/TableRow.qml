// A single data row in the table view

import QtQuick 2.15
import QtQuick.Controls 2.15
import QtQuick.Layouts 2.15

Rectangle {
    id: tableRow

    property string name: ""
    property string value: ""
    property color goodColor: "#000000"
    property color badColor: "#FF0000"
    property bool isValid: true
    property string dataType: "text" // New property to specify the type of data

    function validateText(inputText) {
        if (inputText.length > 3) {
            if (validatorBridge.validate(inputText, dataType)) {
                // Assuming "text" as dataType
                tableRow.value = inputText;
                return true;
            } else {
                return false;
            }
        }
        return false;
    }

    width: parent.width
    height: 50
    Component.onCompleted: {
        console.log("Table row created: " + name + " = " + value + " (" + dataType + ")");
    }

    RowLayout {
        anchors.fill: parent

        TableCell {
            width: parent.width * 0.5
            text: name
            color: tableRow.isValid ? tableRow.goodColor : tableRow.badColor
        }

        TableCell {
            id: valueCell

            width: parent.width * 0.5
            editable: true
            text: value
            color: tableRow.isValid ? tableRow.goodColor : tableRow.badColor
            onEditingFinished: {
                if (tableRow.validateText(value)) {
                    tableRow.isValid = true;
                } else {
                    console.log("Validation failed: " + tableRow.name + " = " + tableRow.value);
                    tableRow.isValid = false;
                }
            }
        }

    }

}
