import QtQuick 2.0
import QtQuick.Controls 2.15
import "."  // Import the TopBar component

ApplicationWindow {
    visible: true
    width: 800
    height: 600
    title: "Main Window"

    // Define the menu bar
    menuBar: MenuBar {
        Menu {
            title: "File"
            MenuItem {
                text: "Save"
                onTriggered: {
                    // Implement Save functionality
                }
            }
            MenuItem {
                text: "Load"
                onTriggered: {
                    // Implement Load functionality
                }
            }
            MenuItem {
                text: "Open"
                onTriggered: {
                    // Implement Open functionality
                }
            }
            MenuItem {
                text: "Create New Patient"
                onTriggered: {
                    // Implement Create New Patient functionality
                }
            }
            MenuItem {
                text: "Close File"
                onTriggered: {
                    // Implement Close File functionality
                }
            }
            MenuItem {
                text: "Print"
                onTriggered: {
                    // Implement Print functionality
                }
            }
            MenuItem {
                text: "Exit"
                onTriggered: {
                    // Implement Exit functionality
                }
            }
        }

        Menu {
            title: "Settings"
            MenuItem {
                text: "Settings Submenu"
                onTriggered: {
                    // Implement Settings Submenu functionality
                }
            }
        }

        Menu {
            title: "Help"
            MenuItem {
                text: "Help Page"
                onTriggered: {
                    // Implement Help Page functionality
                }
            }
            MenuItem {
                text: "About"
                onTriggered: {
                    // Implement About Page functionality
                }
            }
        }
    }

    // Add the top bar
    TopBar {
        id: topBar
        anchors.top: menuBar.bottom
        width: parent.width
    }

    // Load the main content
    Rectangle {
        width: parent.width
        height: parent.height
        // minimumHeight: 600
        color: "#ffffff"
        anchors.top: topBar.bottom
    }
}
