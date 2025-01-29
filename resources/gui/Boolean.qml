import QtQuick 2.15
import QtQuick.Controls 2.15

ComboBox {
    id: booleanComboBox
    property bool booleanValue: false

    model: ListModel {
        ListElement { text: "Yes" }
        ListElement { text: "No" }
    }

    onCurrentIndexChanged: {
        booleanValue = (currentIndex === 0);
        value["value"] = booleanValue;
        console.log("Boolean value: " + booleanValue);

    }

    Component.onCompleted: {
        currentIndex = value.value
        booleanComboBox.model.set(0, {text: translate.tr("k_yes")})
        booleanComboBox.model.set(1, {text: translate.tr("k_no")})
    }
}
