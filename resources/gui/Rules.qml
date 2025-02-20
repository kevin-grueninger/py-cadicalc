import QtQuick 2.15
import QtQuick.Controls 2.15

Item {
    id: rulesPage
    width: parent.width
    height: parent.height

    ListView {
        id: rulesListView
        anchors.fill: parent
        model: rulesModel

        delegate: Item {
            width: parent.width
            height: 30

            Text {
                text: model.rule
                anchors.verticalCenter: parent.verticalCenter
                anchors.left: parent.left
                anchors.leftMargin: 10
                font.pixelSize: 16
            }
        }
    }

    ListModel {
        id: rulesModel
    }

    Component.onCompleted: {
        loadRules()
    }

    function loadRules() {
        var rules = mainBridge.get_rules_text()
        
        console.log("rules: ", rules)
        
        for (var i = 0; i < rules.length; i++) {
            rulesModel.append({"rule": rules[i]})
        }
    }
}
