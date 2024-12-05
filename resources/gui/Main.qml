import "."
import QtQuick 2.0
import QtQuick.Controls 2.15
import QtQuick.Dialogs
import QtQuick.Layouts 1.15

// TODO fix main content layout
ApplicationWindow {
    id: mainWindow

    visible: true
    width: 800
    height: 600
    title: "Cadicalc"

    Topbar {
        id: topBar

        height: 100
        anchors.top: menuBar.bottom
        width: mainWindow.width
    }

    Rectangle {
        // height: parent.height - topBar.height

        id: mainContent

        anchors.top: topBar.bottom
        width: parent.width
        height: parent.height - topBar.height - logConsole.height
        anchors.centerIn: parent

        Loader {
            id: patientLoader

            width: parent.width
            height: parent.height
            anchors.centerIn: parent
            source: "PatientInfo.qml"
        }

        Rectangle {
            id: buttonBar

            color: "lightgrey"
            anchors.bottom: parent.bottom
            width: parent.width
            height: 50

            Button {
                anchors.left: parent.left
                width: 100
                height: 50
                text: "Patient Info"
                onClicked: {
                    patientLoader.source = "PatientInfo.qml";
                }
            }

            Button {
                anchors.right: parent.right
                width: 100
                height: 50
                text: "Patient Data"
                onClicked: {
                    patientLoader.source = "Table.qml";
                }
            }

        }

    }

    LogConsole {
        id: logConsole

        height: 100
        anchors.bottom: parent.bottom
        width: mainWindow.width
    }

    FileDialog {
        id: openDialog

        title: translate.tr("Open File")
        nameFilters: ["Patient toml (*.toml)", "Patient xslx (*.xlsx)"]
        onAccepted: {
            mainBridge.load_file(selectedFile);
        }
    }

    FileDialog {
        id: saveDialog

        title: translate.tr("Save File")
        nameFilters: ["Patient toml (*.toml)", "Patient xslx (*.xlsx)"]
        onAccepted: {
            mainBridge.save_file(selectedFile);
        }
        fileMode: FileDialog.SaveFile
    }

    menuBar: MenuBar {
        Menu {
            title: translate.tr("File")

            MenuItem {
                text: translate.tr("Save")
                onTriggered: {
                    saveDialog.open();
                }
            }

            MenuItem {
                text: translate.tr("Load")
                onTriggered: {
                    openDialog.open();
                }
            }

            MenuItem {
                text: translate.tr("Create New Patient")
                onTriggered: {
                    patientLoader.source = "CreatePatient.qml";
                }
            }

            MenuItem {
                text: translate.tr("Close File")
                onTriggered: {
                    mainBridge.close_file();
                }
            }

            MenuItem {
                text: translate.tr("Print")
                onTriggered: {
                    mainBridge.print_file();
                }
            }

            MenuItem {
                text: translate.tr("Exit")
                onTriggered: {
                    mainBridge.exit();
                }
            }

        }

        Menu {
            title: translate.tr("Settings")

            MenuItem {
                // Implement Settings Submenu functionality

                text: translate.tr("Settings Submenu")
                onTriggered: {
                }
            }

        }

        Menu {
            title: translate.tr("Help")

            MenuItem {
                // Implement Help Page functionality

                text: translate.tr("Help Page")
                onTriggered: {
                }
            }

            MenuItem {
                // Implement About Page functionality

                text: translate.tr("About")
                onTriggered: {
                }
            }

        }

    }

}
