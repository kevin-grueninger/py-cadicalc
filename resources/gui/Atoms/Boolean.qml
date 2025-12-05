// ContentRect {
//     id: booleanWrapper
//     property bool booleanValue: false // Source of truth, defaults to false
//     property bool enabled: true
//     signal valueChanged(bool value)
//     // When booleanValue changes, emit the signal and update the ComboBox
//     onBooleanValueChanged: {
//         valueChanged(booleanValue);
//         var targetIndex = booleanValue ? 0 : 1;
//         if (booleanComboBox.currentIndex !== targetIndex)
//             booleanComboBox.currentIndex = targetIndex;
//     }
//     ComboBox {
//         id: booleanComboBox
//         objectName: "booleanComboBox"
//         x: Style.defaultPadding
//         y: Style.defaultPadding
//         width: parent.width - (2 * Style.defaultPadding)
//         font.family: Style.fontFamily
//         font.pixelSize: Style.fontSizeDefault
//         model: [translate.tr("k_yes"), translate.tr("k_no")]
//         enabled: booleanWrapper.enabled
//         // Initialize currentIndex based on the initial booleanWrapper.booleanValue
//         currentIndex: booleanWrapper.booleanValue ? 0 : 1
//         onCurrentIndexChanged: {
//             // When ComboBox index changes, update booleanWrapper.booleanValue
//             var newBoolValue = (currentIndex === 0);
//             if (booleanWrapper.booleanValue !== newBoolValue)
//                 booleanWrapper.booleanValue = newBoolValue;
//         }
//         contentItem: Text {
//             leftPadding: Style.smallPadding
//             text: booleanComboBox.displayText
//             font: booleanComboBox.font
//             color: booleanComboBox.enabled ? Style.textColor : Style.textColorDisabled
//             verticalAlignment: Text.AlignVCenter
//             elide: Text.ElideRight
//         }
//         indicator: Canvas {
//             id: canvas
//             x: booleanComboBox.width - width - Style.smallPadding
//             y: booleanComboBox.height / 2 - height / 2
//             width: 12
//             height: 8
//             contextType: "2d"
//             onPaint: {
//                 context.reset();
//                 context.moveTo(0, 0);
//                 context.lineTo(width, 0);
//                 context.lineTo(width / 2, height);
//                 context.closePath();
//                 context.fillStyle = booleanComboBox.enabled ? Style.textColor : Style.textColorDisabled;
//                 context.fill();
//             }
//             Connections {
//                 function onPressedChanged() {
//                     canvas.requestPaint();
//                 }
//                 target: booleanComboBox
//             }
//         }
//         background: Rectangle {
//             color: booleanComboBox.enabled ? (booleanComboBox.pressed ? Style.comboBox.backgroundColorPressed : Style.comboBox.backgroundColor) : Style.fieldDisabledColor
//             border.color: booleanComboBox.enabled ? Style.borderColor : Style.borderColorDisabled
//             border.width: Style.borderWidth
//             radius: Style.borderRadius
//         }
//         popup: Popup {
//             y: booleanComboBox.height
//             width: booleanComboBox.width
//             implicitHeight: contentItem.implicitHeight
//             padding: 1
//             contentItem: ListView {
//                 implicitHeight: contentHeight
//                 model: booleanComboBox.popup.visible ? booleanComboBox.delegateModel : null
//                 currentIndex: booleanComboBox.highlightedIndex
//                 ScrollIndicator.vertical: ScrollIndicator {
//                 }
//             }
//             background: Rectangle {
//                 color: Style.fieldBackgroundColor
//                 border.color: Style.borderColor
//                 border.width: Style.borderWidth
//                 radius: Style.borderRadius
//             }
//         }
//     }
//     Connections {
//         function onLanguageChanged() {
//             // Preserve the boolean value when the model/text changes
//             var previousBoolValue = booleanWrapper.booleanValue;
//             booleanComboBox.model = [translate.tr("k_yes"), translate.tr("k_no")];
//             // booleanWrapper.booleanValue will trigger onBooleanValueChanged,
//             // which will set the correct currentIndex.
//             // Or, more directly:
//             if (booleanComboBox.currentIndex !== (previousBoolValue ? 0 : 1))
//                 booleanComboBox.currentIndex = previousBoolValue ? 0 : 1;
//             // Ensure booleanValue itself is not inadvertently changed if currentIndex was -1 during model update
//             if (booleanWrapper.booleanValue !== previousBoolValue)
//                 booleanWrapper.booleanValue = previousBoolValue;
//         }
//         target: translate
//     }
// }

import "../Base"
import Gui 1.0
import QtQuick 2.15
import QtQuick.Controls 2.15
import QtQuick.Layouts 2.15

ContentRect {
    id: booleanWrapper

    property var booleanValue: null // Source of truth, supports null/true/false for Optional[bool]
    property bool enabled: true

    signal valueChanged(var value)

    // When booleanValue changes, emit the signal and update the ComboBox
    onBooleanValueChanged: {
        valueChanged(booleanValue);
        var targetIndex = booleanValue === null ? 2 : (booleanValue ? 0 : 1);
        if (booleanComboBox.currentIndex !== targetIndex)
            booleanComboBox.currentIndex = targetIndex;

    }

    CComboBox {
        id: booleanComboBox

        anchors.left: parent.left
        anchors.right: parent.right
        anchors.top: parent.top

        objectName: "booleanComboBox"
        model: [translate.tr("k_yes"), translate.tr("k_no"), translate.tr("k_unknown")]
        enabled: booleanWrapper.enabled
        // Initialize currentIndex based on the initial booleanWrapper.booleanValue
        currentIndex: booleanValue === null ? 2 : (booleanValue ? 0 : 1)
        onCurrentIndexChanged: {
            // When ComboBox index changes, update booleanWrapper.booleanValue
            var newBoolValue = (currentIndex === 0) ? true : ((currentIndex === 1) ? false : null);
            if (booleanWrapper.booleanValue !== newBoolValue)
                booleanWrapper.booleanValue = newBoolValue;

        }
    }

    Connections {
        function onLanguageChanged() {
            // Preserve the boolean value when the model/text changes
            var previousBoolValue = booleanWrapper.booleanValue;
            booleanComboBox.model = [translate.tr("k_yes"), translate.tr("k_no"), translate.tr("k_unknown")];
            // booleanWrapper.booleanValue will trigger onBooleanValueChanged,
            // which will set the correct currentIndex.
            // Or, more directly:
            var targetIndex = previousBoolValue === null ? 2 : (previousBoolValue ? 0 : 1);
            if (booleanComboBox.currentIndex !== targetIndex)
                booleanComboBox.currentIndex = targetIndex;

            // Ensure booleanValue itself is not inadvertently changed if currentIndex was -1 during model update
            if (booleanWrapper.booleanValue !== previousBoolValue)
                booleanWrapper.booleanValue = previousBoolValue;

        }

        target: translate
    }

}
