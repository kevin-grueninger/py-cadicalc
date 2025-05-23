// TableCell.qml - A styled cell component for tables
import QtQuick 2.15
import QtQuick.Controls 2.15
import ".." as Gui
import "../Style"

Rectangle {
    id: baseCell
    
    // Default properties
    property string text: ""
    property bool editable: false
    property bool isValid: true
    property string errorMessage: ""
    property bool fontBold: false
    
    // Style properties
    property color backgroundColor: Style.table.backgroundColor
    property color borderColor: isValid ? Style.table.borderColor : Style.borderColorError
    property int borderWidth: Style.table.borderWidth
    property int padding: Style.table.cellPadding
    
    // Signals
    signal valueChanged(string value)
    signal validationError(var errorReport)
    
    // Color and border setup
    color: backgroundColor
    border {
        color: borderColor
        width: borderWidth
    }
    
    implicitHeight: Style.table.rowHeight
    
    // Input/display component
    Loader {
        id: contentLoader
        anchors {
            fill: parent
            margins: baseCell.padding
        }
        
        sourceComponent: baseCell.editable ? editableComponent : displayComponent
    }
    
    // Error indicator
    Rectangle {
        id: errorIndicator
        visible: !baseCell.isValid
        anchors {
            right: parent.right
            top: parent.top
            margins: 2
        }
        width: 6
        height: 6
        radius: 3
        color: Style.textColorError
    }
    
    // Error popup
    Popup {
        id: errorPopup
        x: 0
        y: parent.height
        width: parent.width
        visible: !baseCell.isValid && baseCell.errorMessage && baseCell.errorMessage.length > 0
        
        background: Rectangle {
            color: Style.textColorError
            radius: Style.borderRadius
            opacity: 0.9
        }
        
        contentItem: Text {
            text: baseCell.errorMessage
            color: "white"
            font.pixelSize: Style.fontSizeSmall
            padding: Style.smallPadding
            wrapMode: Text.WordWrap
        }
        
        onVisibleChanged: {
            if (visible) {
                errorPopupTimer.restart()
            }
        }
        
        Timer {
            id: errorPopupTimer
            interval: 5000
            onTriggered: errorPopup.visible = false
        }
    }
    
    // Editable component
    Component {
        id: editableComponent
        
        TextField {
            id: textField
            text: baseCell.text
            selectByMouse: true
            
            font {
                family: Style.fontFamily
                pixelSize: Style.fontSizeDefault
                bold: baseCell.fontBold
            }
            
            color: Style.textColor
            verticalAlignment: Text.AlignVCenter
            
            background: Rectangle {
                color: Style.fieldBackgroundColor
                radius: Style.borderRadius / 2
            }
            
            onEditingFinished: {
                baseCell.text = text
                baseCell.valueChanged(text)
            }
        }
    }
    
    // Display component
    Component {
        id: displayComponent
        
        Text {
            id: textDisplay
            text: baseCell.text
            
            font {
                family: Style.fontFamily
                pixelSize: Style.fontSizeDefault
                bold: baseCell.fontBold
            }
            
            color: Style.textColor
            verticalAlignment: Text.AlignVCenter
            elide: Text.ElideRight
            wrapMode: Text.WordWrap
        }
    }
    
    // Show validation error
    function showValidationError(errorReport) {
        baseCell.isValid = false
        baseCell.errorMessage = errorReport.message || "Invalid value"
        validationError(errorReport)
    }
    
    // Reset validation state
    function resetValidation() {
        baseCell.isValid = true
        baseCell.errorMessage = ""
    }
}
