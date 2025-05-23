import QtQuick 2.15
import QtQuick.Controls 2.15
import QtQuick.Layouts 2.15
import "../" as Gui
import "../Style"

Component {
    id: stringComponent
        
    Rectangle {
        color: Style.table.backgroundColor
        anchors.fill: parent
        
        ColumnLayout {
            spacing: Style.defaultMargin
            anchors.fill: parent
            anchors.margins: Style.smallMargin
            
            Rectangle {
                color: Style.fieldBackgroundColor
                border.color: Style.borderColor
                border.width: Style.borderWidth
                radius: Style.borderRadius
                Layout.fillWidth: true
                Layout.fillHeight: true
                
                TextInput {
                    id: textInput
                    property string validatedText: ""
                    
                    anchors.fill: parent
                    anchors.margins: Style.defaultPadding
                    text: valueLoader.value["value"] ? valueLoader.value["value"].toString() : translate.tr("k_na")
                    selectByMouse: true
                    verticalAlignment: Text.AlignVCenter
                    color: Style.textColor
                    font.family: Style.fontFamily
                    font.pixelSize: Style.fontSizeDefault
                    
                    onTextChanged: {
                        if (textInput.text !== textInput.validatedText) {
                            textInput.validatedText = textInput.text;
                            valueLoader.value["value"] = textInput.text;
                            tableRowChanged(valueLoader.value["value"]);
                        }
                    }
                    
                    onActiveFocusChanged: {
                        if (!activeFocus && textInput.text !== textInput.validatedText) {
                            textInput.validatedText = textInput.text;
                            valueLoader.value["value"] = textInput.text;
                            tableRowChanged(valueLoader.value["value"]);
                        }
                    }
                }
            }
        }
    }
}
