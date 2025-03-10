import QtQuick 2.15
import QtQuick.Controls 2.15

Item {
    id: rulesPage

    function loadRules() {
        var rules = mainBridge.get_rules_text();
        for (var i = 0; i < rules.length; i++) {
            rulesModel.append({
                "identifier": rules[i].identifier,
                "expression": rules[i].expression
            });
        }
    }

    width: parent.width
    height: parent.height
    Component.onCompleted: {
        loadRules();
    }

    ListView {
        id: rulesListView

        anchors.fill: parent

        model: rulesModel

        delegate: Item {
            width: parent.width
            height: 50

            // Text {
            //     text: model.rule
            //     anchors.verticalCenter: parent.verticalCenter
            //     anchors.left: parent.left
            //     anchors.leftMargin: 10
            //     font.pixelSize: 16
            // }
            Rectangle {
                border.width: 1
                border.color: "black"
                color: "beige"
                height: parent.height
                width: parent.width

                Rule {
                    id: rule
                    height: parent.height
                    width: parent.width
                    identifier: model.identifier
                    expression: model.expression
                    divider_width: 1
                    anchors.verticalCenter: parent.verticalCenter
                }

            }

        }

    }

    ListModel {
        id: rulesModel
    }

}
