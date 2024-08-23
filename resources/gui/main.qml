// Main Window Pane
import QtQuick 2.0
import QtQuick.Controls 2.0
import QtQuick.Layouts 1.3

Pane {
    id: mainPane

    width: 800
    height: 600
    visible: true

    // Main Pane Top Bar
    Rectangle {
        id: topBar

        width: parent.width
        height: 50
        color: "lightblue"

        Text {
            id: title

            text: "Main Window"
            anchors.centerIn: parent
        }

    }

    // Main Pane Content
    Rectangle {
        id: content

        width: parent.width
        height: parent.height - topBar.height
        anchors.top: topBar.bottom
        color: "lightgray"

        // Main Pane Content Layout
        ColumnLayout {
            id: contentLayout

            anchors.fill: parent
            spacing: 10

            // Main Pane Content Buttons
            Button {
                id: button1

                text: "Button 1"
                Layout.fillWidth: true
                onClicked: {
                    console.log("Button 1 Clicked");
                }
            }

            Button {
                id: button2

                text: "Button 2"
                Layout.fillWidth: true
                onClicked: {
                    console.log("Button 2 Clicked");
                }
            }

            Button {
                id: button3

                text: "Button 3"
                Layout.fillWidth: true
                onClicked: {
                    console.log("Button 3 Clicked");
                }
            }

        }

    }

}
