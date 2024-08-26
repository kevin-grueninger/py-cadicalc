// The top par for the main panel with fake menu bar and user profile icon
import QtQuick 2.0
import QtQuick.Controls 2.0

Pane {
    // color: "lightblue"

    id: topBar

    width: parent.width

    // Top Bar Menu
    Rectangle {
        // color: "lightgreen"

        id: menu

        width: 50
        height: parent.height

        Text {
            id: menuText

            text: "Menu"
            anchors.centerIn: parent
        }

    }

    // Top Bar Title
    Text {
        id: title

        text: "Main Window"
        anchors.centerIn: parent
    }

    // Top Bar User Profile
    Rectangle {
        id: profile

        width: 50
        height: parent.height
        color: "lightgreen"

        Text {
            id: profileText

            text: "User"
            anchors.centerIn: parent
        }

    }

}
