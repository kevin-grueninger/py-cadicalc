import QtQuick 2.15
import QtQuick.Controls 2.15
import QtQuick.Controls.Basic 2.15
import QtQuick.Layouts 2.15
import "." as Gui
import "./Style"

Rectangle {
    id: selectLanguageButton
    
    color: "transparent" // Make background transparent to blend with menu bar

    property var languages: translate.getLanguages()
    property var language: translate.getLanguage()

    function getCurrentIndex() {        for (var i = 0; i < languages.length; i++) {
            if (languages[i] === translate.language)
                return i;
        }
        return 0;
    }
    
    RoundButton {
        id: languageButton

        property int currentIndex: getCurrentIndex()

        anchors.fill: parent
        anchors.margins: 1
        radius: Style.borderRadius
        padding: 2
        
        // Make button background transparent or match menu bar color
        background: Rectangle {
            color: languageButton.pressed ? Style.button.backgroundColorPressed : "transparent"
            radius: languageButton.radius
        }
        
        onClicked: {
            languagePopup.open();
            translate.languageChanged.connect(languagePopup.close);
        }

        Popup {
            id: languagePopup

            objectName: "languagePopup"
            y: languageButton.height + 2
            // Position aligned with button
            x: -languagePopup.width + languageButton.width
            width: 160
            padding: 2
            // Configure popup styling
            background: Rectangle {
                color: Style.panel.backgroundColor
                border.color: Style.panel.borderColor
                border.width: Style.panel.borderWidth
                radius: Style.panel.borderRadius
            }

            contentItem: ListView {
                implicitHeight: contentHeight
                model: selectLanguageButton.languages
                clip: true                
                delegate: ItemDelegate {
                    width: parent.width
                    height: 32
                    highlighted: selectLanguageButton.language === modelData
                    
                    background: Rectangle {
                        color: parent.highlighted ? Style.highlightColor : 
                               parent.hovered ? Style.button.backgroundColorHover : "transparent"
                    }
                    
                    onClicked: {
                        translate.language = selectLanguageButton.languages[index];
                        languageButton.currentIndex = selectLanguageButton.getCurrentIndex();
                        languagePopup.close();
                        translate.setLanguage(translate.language);
                    }

                    contentItem: RowLayout {
                        spacing: 5
                        anchors.fill: parent
                        anchors.leftMargin: 5

                        Image {
                            source: "../images/" + modelData + ".svg"
                            Layout.preferredHeight: 20
                            Layout.preferredWidth: 20
                            sourceSize.width: 40
                        }
                        
                        Text {
                            text: modelData
                            Layout.fillWidth: true
                            verticalAlignment: Text.AlignVCenter
                            color: Style.textColor
                        }
                    }
                }
            }
        }
    }

    Image {
        sourceSize.width: 30
        source: "../images/" + languages[languageButton.currentIndex] + ".svg"
        anchors.centerIn: parent
        width: parent.width - 6
        height: parent.height - 6
        fillMode: Image.PreserveAspectFit
    }

    ToolTip {
        id: languageTooltip
        text: translate.tooltip("k_t_select_language")
        visible: languageButton.hovered
        parent: languageButton
    }
}
