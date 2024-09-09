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
                    mainBridge.save_file()
                }
            }
            MenuItem {
                text: "Load"
                onTriggered: {
                    mainBridge.load_file()
                    // Implement Load functionality
                }
            }
            MenuItem {
                text: "Create New Patient"
                onTriggered: {
                    mainBridge.create_file()
                }
            }
            MenuItem {
                text: "Close File"
                onTriggered: {
                    mainBridge.close_file()
                }
            }
            MenuItem {
                text: "Print"
                onTriggered: {
                    mainBridge.print_file()
                }
            }
            MenuItem {
                text: "Exit"
                onTriggered: {
                    mainBridge.exit()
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
    Topbar {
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

        TableRow {
            id: tableRow
            anchors.fill: parent
            name: "tableRow"
            value: "Table.qml"
        } 
    }
}
