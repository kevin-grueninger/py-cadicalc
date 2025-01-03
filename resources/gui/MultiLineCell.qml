pragma ComponentBehavior: Bound

import QtQuick 2.15
import QtQuick.Layouts 2.15
import QtQuick.Controls 2.15


Rectangle {
    id: cell

    property var value: {}
    property bool editable: false
    property var onEditingFinished: null
    
    
    function flatten_dict_to_list(data) {
        var result = {}
        for (var key in data) {
            if (typeof data[key] === "object") {
                var sub_result = flatten_dict_to_list(data[key])
                for (var sub_key in sub_result) {
                    result[key + "." + data[key][sub_key]] = sub_result[sub_key]
                }
            } else {
                result[key] = data[key]
            }
        }
        return Array.toString(result)
    } 
    

    function var_is_object(value) {
        return typeof x === 'object' && !Array.isArray(x) && x !== null
    }


    border.color: "#000000"
    border.width: 1

    ScrollView {
        id: scrollView
        anchors.fill: parent
        anchors.margins: 5
        clip: true
        
        ColumnLayout {
            id: columnLayout
            width: scrollView.width
            spacing: 5

            Repeater {
                id: cellRepeater
                model: Object.keys(cell.value)
                
                delegate: Item {
                    required property var modelData
                    id: cellRow
                    width: columnLayout.width
                    implicitHeight: rowLayout.implicitHeight

                    property var subValue: {
                        if (var_is_object(cell.value[cellRow.modelData])) {
                            return flatten_dict_to_list(cell.value[cellRow.modelData]).toString()
                        }

                        return cell.value[cellRow.modelData]
                    }
                    RowLayout {
                        id: rowLayout
                        width: parent.width
                        spacing: 10
                        Text {
                            Layout.preferredWidth: parent.width * 0.4
                            text: cellRow.modelData || "No Name"
                            font.bold: true
                            elide: Text.ElideRight
                        }
                        TextField {
                            Layout.preferredWidth: parent.width * 0.6
                            text: cellRow.subValue
                        }
                    }
                }
            }
        }
    }
}