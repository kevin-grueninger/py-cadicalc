// The programs top bar as described in the design document

// The top par for the main panel with fake menu bar and user profile icon
import QtQuick 2.15
import QtQuick.Controls 2.15

Rectangle {
    id: topBar
    height: 50
    color: "#333333"

    // User profile icon
    Rectangle {
        id: userProfile
        width: 30
        height: 30
        color: "#ffffff"
        anchors.right: parent.right
        anchors.verticalCenter: parent.verticalCenter

        // User profile icon image
        Image {
            // source: "user_profile_icon.png"
            anchors.centerIn: parent
            width: 20
            height: 20
        }
    }
}
