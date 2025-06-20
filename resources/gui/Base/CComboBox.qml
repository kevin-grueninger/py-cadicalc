import "../Style"
import Gui 1.0
import QtQuick 2.15
import QtQuick.Controls 2.15

ComboBox {
    id: baseComboBox
    
    property string placeholderText: ""
    property color borderColorOverride: "transparent"  // Default to transparent instead of undefined
    
    // Simplified version for Qt 6 compatibility
    // Custom styling would need to be implemented differently in Qt 6
    implicitWidth: 120
    implicitHeight: Style.inputFieldHeight || 30
    
}
