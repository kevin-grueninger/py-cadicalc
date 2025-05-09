import QtQuick 2.15
import QtQuick.Controls 2.15
import QtQuick.Layouts 2.15
import "." as Gui

Item {
    id: baseBoolean
    
    property bool booleanValue: false
    property color backgroundColor: Style.panel.backgroundColor
    property color activeColor: Style.accentColor
    property color inactiveColor: Style.backgroundColor
    property color borderColor: Style.panel.borderColor
    property int borderWidth: Style.panel.borderWidth
    property int borderRadius: Style.panel.borderRadius
    
    signal valueChanged(bool value)
    
    implicitHeight: 40
    implicitWidth: 120
    
    RowLayout {
        anchors.fill: parent
        spacing: Style.defaultMargin
        
        Gui.RadioButton {
            id: yesOption
            checked: booleanValue
            text: translate.tr("k_yes")
            onCheckedChanged: {
                if (checked) {
                    noOption.checked = false;
                    booleanValue = true;
                    baseBoolean.valueChanged(true);
                }
            }
        }
        
        Gui.RadioButton {
            id: noOption
            checked: !booleanValue
            text: translate.tr("k_no")
            onCheckedChanged: {
                if (checked) {
                    yesOption.checked = false;
                    booleanValue = false;
                    baseBoolean.valueChanged(false);
                }
            }
        }
    }
    
    // Update the buttons when booleanValue changes externally
    onBooleanValueChanged: {
        yesOption.checked = booleanValue;
        noOption.checked = !booleanValue;
    }
    
    // Update translation when language changes
    Connections {
        target: translate
        function onLanguageChanged() {
            yesOption.text = translate.tr("k_yes");
            noOption.text = translate.tr("k_no");
        }
    }
}
