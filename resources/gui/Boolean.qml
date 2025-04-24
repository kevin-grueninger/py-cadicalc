import QtQuick 2.15
import QtQuick.Controls 2.15

ComboBox {
    id: booleanComboBox
    property bool booleanValue: false

    model: ListModel {
        ListElement { text: "Yes" }
        ListElement { text: "No" }
    }

    // width: parent ? parent.width : 200
    // height: parent ? parent.height : 50
    onCurrentIndexChanged: {
        booleanValue = (currentIndex === 0);
        value["value"] = booleanValue;
    }

    Component.onCompleted: {
        currentIndex = value.value;

        
    }
    model: [translate.tr("k_yes"), translate.tr("k_no")]

    Connections {
        function onLanguageChanged() {
            booleanComboBox.model.set(0, {
                "text": translate.tr("k_yes")
            });
            booleanComboBox.model.set(1, {
                "text": translate.tr("k_no")
            });
        }

        target: translate
    }

}
