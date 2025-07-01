import Gui 1.0
import QtQuick 2.15
import QtQuick.Controls 2.15
import QtQuick.Layouts 2.15
import "Base"

// Rectangle that contains a NumberField for number input
Rectangle {
    id: numberFieldRect

    property var value: null
    property bool editable: true
    property int decimalPlaces: 0
    property real minValue: Number.NEGATIVE_INFINITY
    property real maxValue: Number.POSITIVE_INFINITY

    // Custom signal with parameter to avoid conflict with auto-generated valueChanged signal
    signal valueEdited(var newValue)

    width: parent.width
    color: Style.fieldBackgroundColor
    border.color: Style.borderColor
    border.width: Style.borderWidth
    radius: Style.borderRadius
    implicitHeight: Math.max(numberField.implicitHeight + (2 * Style.defaultPadding), 50)

    NumberField {
        id: numberField

        anchors.fill: parent
        anchors.margins: Style.defaultPadding
        text: value !== null && value !== undefined ? value.toString() : ""
        readOnly: !editable
        decimalPlaces: numberFieldRect.decimalPlaces
        minValue: numberFieldRect.minValue
        maxValue: numberFieldRect.maxValue
        
        onValueEdited: function(numValue) {
            numberFieldRect.valueEdited(numValue);
        }
    }
}
