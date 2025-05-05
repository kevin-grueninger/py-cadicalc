import QtQuick 2.15
import QtQuick.Controls 2.15

ComboBox {
    id: booleanComboBox

    property bool booleanValue: false
    property bool storedValue: false

    signal valueChanged(bool value)

    // width: parent ? parent.width : 200
    // height: parent ? parent.height : 50
    onCurrentIndexChanged: {
        booleanValue = (currentIndex === 0);
        value["value"] = booleanValue;
        storedValue = booleanValue;
        valueChanged(booleanValue);
    }
    
    Component.onCompleted: {
        storedValue = value.value === true;
        booleanValue = storedValue;
        currentIndex = storedValue ? 0 : 1;
    }
    
    model: [translate.tr("k_yes"), translate.tr("k_no")]

    Connections {
        function onLanguageChanged() {
            var previousValue = storedValue;
            booleanComboBox.model = [translate.tr("k_yes"), translate.tr("k_no")];
            booleanComboBox.currentIndex = previousValue ? 0 : 1;
        }

        target: translate
    }
}
