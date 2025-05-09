import QtQuick 2.15
import QtQuick.Controls 2.15
import ".." as Gui
import "../"

ComboBox {
    id: baseComboBox
    
    property string placeholderText: ""
    property color borderColorOverride: undefined
    
    // Apply styling from Style singleton
    background: Rectangle {
        implicitWidth: 120
        implicitHeight: Style.inputHeight
        color: baseComboBox.enabled ? Style.comboBox.backgroundColor : Style.comboBox.backgroundColorDisabled
        border.color: {
            if (borderColorOverride !== undefined) {
                return borderColorOverride;
            }
            return baseComboBox.enabled ? 
                (baseComboBox.focus ? Style.comboBox.borderColorFocus : Style.comboBox.borderColor) : 
                Style.comboBox.borderColorDisabled;
        }
        border.width: Style.comboBox.borderWidth
        radius: Style.comboBox.borderRadius
    }
    
    contentItem: Text {
        leftPadding: 10
        rightPadding: baseComboBox.indicator.width + baseComboBox.spacing
        text: baseComboBox.displayText || placeholderText
        font.family: Style.fontFamily
        font.pixelSize: Style.fontSizeDefault
        color: {
            if (!baseComboBox.enabled) {
                return Style.comboBox.textColorDisabled;
            }
            if (baseComboBox.displayText === "" && placeholderText !== "") {
                return Style.comboBox.placeholderTextColor;
            }
            return Style.comboBox.textColor;
        }
        verticalAlignment: Text.AlignVCenter
        elide: Text.ElideRight
    }
    
    delegate: ItemDelegate {
        width: baseComboBox.width
        contentItem: Text {
            text: modelData || ""
            color: Style.comboBox.textColor
            font.family: Style.fontFamily
            font.pixelSize: Style.fontSizeDefault
            verticalAlignment: Text.AlignVCenter
            elide: Text.ElideRight
        }
        highlighted: baseComboBox.highlightedIndex === index
        background: Rectangle {
            color: highlighted ? Style.comboBox.highlightColor : Style.comboBox.backgroundColor
        }
    }
    
    popup: Popup {
        y: baseComboBox.height
        width: baseComboBox.width
        implicitHeight: contentItem.implicitHeight
        padding: 1
        
        contentItem: ListView {
            clip: true
            implicitHeight: contentHeight
            model: baseComboBox.popup.visible ? baseComboBox.delegateModel : null
            currentIndex: baseComboBox.highlightedIndex
            
            ScrollIndicator.vertical: ScrollIndicator { }
        }
        
        background: Rectangle {
            color: Style.comboBox.backgroundColor
            border.color: Style.comboBox.borderColor
            border.width: Style.comboBox.borderWidth
            radius: Style.comboBox.borderRadius
        }
    }
}
