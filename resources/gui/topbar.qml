// The programs top bar as described in the design document

// The top par for the main panel with fake menu bar and user profile icon
import QtQuick 2.15
import QtQuick.Controls 2.15
import QtQuick.Layouts 2.15

Rectangle {
    id: topBar

    property var patient: patientDataModel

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
                    name: "patient.patient_props.name"
                    dob: new Date()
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
            if (patient && patient.is_loaded) {
                userProfileLoader.sourceComponent = profileComponent;
                if (userProfileLoader.item) {
                    userProfileLoader.item.name = patient.name;
                    userProfileLoader.item.dob = new Date(patient.dob);
                }
            } else {
                userProfileLoader.sourceComponent = emptyProfileComponent;
            }
        }

        target: patient
    }

}
