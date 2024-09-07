// The programs top bar as described in the design document

// The top par for the main panel with fake menu bar and user profile icon
import QtQuick 2.15
import QtQuick.Controls 2.15
import QtQuick.Layouts 2.15

Rectangle {
    id: topBar

    height: 100
    color: "#333333"

    // User profile icon
    Rectangle {
        id: userProfile

        radius: 10
        width: 200
        height: 80
        color: "#ffffff"

        anchors {
            right: parent.right
            // rightMargin: 10
            verticalCenter: parent.verticalCenter
        }

        MouseArea {
            // Add your custom click handling logic here

            anchors.fill: parent
            onClicked: {
                topbarBridge.open_profile()
            }

            RowLayout {
                id: userProfileLayout

                //grow
                anchors.fill: parent

                anchors {
                    // rightMargin: 10

                    left: parent.left
                    leftMargin: 10
                }

                ColumnLayout {
                    id: userProfileDetails

                    Text {
                        id: userProfileName

                        // User profile name
                        text: "Max Mustermann"
                        font.pixelSize: 12
                        Layout.alignment: Qt.AlignLeft
                    }

                    Text {
                        id: userProfileDob

                        text: "01/01/2000"
                        font.pixelSize: 12
                        Layout.alignment: Qt.AlignLeft
                    }

                }
                // User profile icon image

                Rectangle {
                    width: 80
                    height: 80
                    color: "#ffffff"
                    border.color: "#000000"
                    border.width: 5
                    radius: 10
                    Layout.alignment: Qt.AlignRight

                    Image {
                        id: userProfileIcon

                        // source: "user_profile_icon.png"
                        width: 50
                        height: 50

                        anchors {
                            centerIn: parent
                        }

                    }

                }

            }

        }

    }

}
