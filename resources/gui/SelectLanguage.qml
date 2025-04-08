import QtQuick 2.15
import QtQuick.Controls 2.15
import QtQuick.Controls.Basic 2.15
import QtQuick.Layouts 2.15

Rectangle {
    id: selectLanguageButton

    property var languages: ["de-de", "en-gb"]
    property var language_flags: ["\ud83c\udde9\ud83c\uddea", "\ud83c\uddec\ud83c\uddea"]

    function getCurrentIndex() {
        for (var i = 0; i < languages.length; i++) {
            if (languages[i] === translate.language)
                return i;

        }
        return 0;
    }

    RoundButton {
        id: languageButton

        property int currentIndex: getCurrentIndex()

        anchors.fill: parent
        radius: 10 // Rounded corners
        onClicked: {
            languagePopup.open();
            translate.languageChanged.connect(languagePopup.close);
        }

        Popup {
            id: languagePopup

            objectName: "languagePopup"
            y: languageButton.height
            x: languageButton.x - 100
            width: 200
            padding: 0
            closePolicy: Popup.CloseOnPressOutside | Popup.CloseOnEscape

            contentItem: ListView {
                implicitHeight: contentHeight
                model: selectLanguageButton.languages
                clip: true

                delegate: ItemDelegate {
                    width: parent.width
                    onClicked: {
                        translate.language = selectLanguageButton.languages[index];
                        console.log("Language changed to: " + translate.language);
                        languageButton.currentIndex = selectLanguageButton.getCurrentIndex();
                        languagePopup.close();
                        translate.setLanguage(translate.language);
                    }

                    contentItem: RowLayout {
                        spacing: -5

                        Image {
                            source: "../images/" + modelData + ".svg"
                            height: 20
                            width: 20
                            sourceSize.width: 40
                        }

                        Text {
                            text: modelData
                        }

                    }

                }

            }

        }

    }

    Image {
        sourceSize.width: 40
        source: "../images/" + languages[languageButton.currentIndex] + ".svg"
        anchors.fill: parent
        fillMode: Image.PreserveAspectFit
    }

}
