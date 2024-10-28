import QtQuick 2.15
import QtQuick.Controls 2.15
import QtQuick.Layouts 2.15

RowLayout {
    id: userProfileLayout

    property string name
    property string dob

    anchors.fill: parent
    anchors.left: parent.left
    anchors.leftMargin: 10

    ColumnLayout {
        Text {
            id: userProfileName

            // User profile name
            text: name
            font.pixelSize: 12
            Layout.alignment: Qt.AlignLeft
        }

        Text {
            id: userProfileDob

            text: dob
            font.pixelSize: 12
            Layout.alignment: Qt.AlignLeft
        }

    }

    Rectangle {
        width: 40
        height: 40
        color: "#ffffff"
        border.color: "#000000"
        border.width: 3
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
