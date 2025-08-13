// The programs top bar as described in the design document

// The top par for the main panel with fake menu bar and user profile icon
import QtQuick 2.15
import QtQuick.Controls 2.15
import QtQuick.Layouts 2.15

Rectangle {
    id: topBar

    property var patient: patientDataModel

    function loadPatientData() {
        if (patient && patient.is_loaded) {
            userProfileLoader.sourceComponent = profileComponent;
            if (userProfileLoader.item) {
                userProfileLoader.item.name = patient.name;
                userProfileLoader.item.dob = patient.get_field("dob");
            }
        } else {
            userProfileLoader.sourceComponent = emptyProfileComponent;
        }
    }

    Component.onCompleted: {
        if (patient.is_loaded)
            loadPatientData();
        
        // Initialize file path display
        if (topbarBridge)
            topbarBridge.update_file_path_display();
    }
    onVisibleChanged: {
        if (visible && patient.is_loaded)
            loadPatientData();

    }
    height: 100
    color: "#333333"

    // File status display area
    Rectangle {
        id: fileStatusArea
        width: 300
        height: 30
        color: "transparent"
        anchors.left: parent.left
        anchors.leftMargin: 20
        anchors.verticalCenter: parent.verticalCenter

        Text {
            id: filePathText
            text: topbarBridge.active_file_name || "Untitled"
            color: "#ffffff"
            font.pixelSize: 14
            font.family: "Arial"
            anchors.left: parent.left
            anchors.verticalCenter: parent.verticalCenter
            elide: Text.ElideLeft
            width: parent.width - 20
        }

        // Tooltip showing full path on hover
        MouseArea {
            id: filePathMouseArea
            anchors.fill: parent
            hoverEnabled: true
            
            ToolTip {
                id: filePathTooltip
                text: topbarBridge.active_file_path || "No file loaded"
                visible: filePathMouseArea.containsMouse && topbarBridge.active_file_path
                delay: 500
            }
        }
    }

    // User profile icon
    Rectangle {
        id: userProfile

        radius: 10
        width: 200
        height: 80
        color: "#ffffff"

        anchors {
            right: parent.right
            verticalCenter: parent.verticalCenter
        }

        MouseArea {
            anchors.fill: parent
            onClicked: {
                topbarBridge.open_profile();
            }

            Component {
                id: emptyProfileComponent

                Rectangle {
                    anchors.fill: parent
                }

            }

            Component {
                id: profileComponent

                Profile {
                    Layout.alignment: Qt.AlignLeft
                    anchors.fill: parent
                }

            }

            Loader {
                id: userProfileLoader

                sourceComponent: emptyProfileComponent
            }

        }

    }

    Connections {
        function onPatientLoaded() {
            loadPatientData();
        }

        target: patient
    }

    // Connection to update file path display
    Connections {
        target: topbarBridge
        function onActiveFilePathChanged() {
            filePathText.text = topbarBridge.active_file_name || "Untitled"
        }
    }

}
