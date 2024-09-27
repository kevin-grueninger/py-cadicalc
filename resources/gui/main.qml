import "."
import QtQuick 2.0
import QtQuick.Controls 2.15

// TODO fix main content layout
ApplicationWindow {
    id: mainWindow

    visible: true
    width: 800
    height: 600
    title: "Cadicalc"

    Topbar {
        id: topBar

        anchors.top: menuBar.bottom
        width: mainWindow.width
    }

    Column {
        // Add the top bar
        // LogConsole {
        //     height: 200
        //     anchors.bottom: parent.bottom
        // }

        anchors.top: topBar.bottom

        // Load the main content
        Rectangle {
            id: mainContent

            width: mainWindow.width
            color: "#ffffff"
            anchors.bottom: LogConsole.top
            anchors.fill: parent

            StackView {
                id: stackView

                initialItem: undefined
                width: mainWindow.width
                height: mainContent.height - 50
                anchors.top: mainContent.top
                anchors.bottom: LogConsole.top
            }

            // Button bar
            Rectangle {
                id: buttonBar

                width: mainWindow.width
                height: 50
                // anchors.top: stackView.bottom
                anchors.bottom: mainContent.bottom

                Button {
                    id: patientInfoButton

                    width: 100
                    text: "Patient Info"
                    onClicked: {
                        stackView.push("PatientInfo.qml");
                    }
                }

                Button {
                    id: tableButton

                    width: 100
                    anchors.right: parent.right
                    text: "Table"
                    onClicked: {
                        stackView.push("Table.qml");
                    }
                }

            }

            LogConsole {
                id: logConsole

                anchors.bottom: parent.bottom
                anchors.top: buttonBar.bottom
                width: mainWindow.width
                height: 200
            }

        }

    }

    menuBar: MenuBar {
        Menu {
            title: "File"

            MenuItem {
                text: "Save"
                onTriggered: {
                    mainBridge.save_file();
                }
            }

            MenuItem {
                // Implement Load functionality

                text: "Load"
                onTriggered: {
                    mainBridge.load_file();
                }
            }

            MenuItem {
                text: "Create New Patient"
                onTriggered: {
                    mainBridge.create_file();
                }
            }

            MenuItem {
                text: "Close File"
                onTriggered: {
                    mainBridge.close_file();
                }
            }

            MenuItem {
                text: "Print"
                onTriggered: {
                    mainBridge.print_file();
                }
            }

            MenuItem {
                text: "Exit"
                onTriggered: {
                    mainBridge.exit();
                }
            }

        }

        Menu {
            title: "Settings"

            MenuItem {
                // Implement Settings Submenu functionality

                text: "Settings Submenu"
                onTriggered: {
                }
            }

        }

        Menu {
            title: "Help"

            MenuItem {
                // Implement Help Page functionality

                text: "Help Page"
                onTriggered: {
                }
            }

            MenuItem {
                // Implement About Page functionality

                text: "About"
                onTriggered: {
                }
            }

        }

    }

}
