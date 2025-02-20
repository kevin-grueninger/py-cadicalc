import QtQuick 2.15
import QtQuick.Layouts 2.15
import QtQuick.Controls 2.15
import Cadicalc 1.0

Rectangle {
    id: cell

    property var value: {}
    property bool editable: false
    property var onEditingFinished: null

    Layout.fillWidth: true;
    
    GridLayout {
      id: grid
      columns: 2
      anchors.fill: parent
      property var titles: Object.keys(cell.value)
      property var values: {
        var values = []
        for (var val of Object.values(cell.value)) {
          console.log(val + ": " + JSON.stringify(val["value"]))
          values.push(val["value"])
        }
        return values
      }

      Repeater {
        model: grid.titles
        Text {
          Layout.row: index
          Layout.column: 0
          Layout.fillWidth: true
          Layout.fillHeight: true
          text: modelData
        }
      }

      Repeater {
        model: grid.values
          Layout.fillWidth: true;
          Text {
            Layout.row: index
            Layout.column: 1
            Layout.fillWidth: true
            Layout.fillHeight: true
            text: modelData
          }
      }

    }
}
