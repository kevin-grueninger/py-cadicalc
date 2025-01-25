import QtQuick 2.15
import QtQuick.Controls 2.15

Row {
    id: tupleRow

    property var data: ["a", "b", "c", "d", "e"]

    Repeater {
        model: tupleRow.data

        Text {
            text: modelData
            font.bold: true
            padding: 5
            width: tupleRow.data.length > 0 ? tupleRow.width / tupleRow.data.length : 0
        }

    }

}
