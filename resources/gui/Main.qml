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
                text: translate.tr("k_patient_info")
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

        title: translate.tr("k_open_file")
        nameFilters: ["Patient toml (*.toml)", "Patient xslx (*.xlsx)"]
        onAccepted: {
            mainBridge.load_file(selectedFile);
        }
    }

    FileDialog {
        id: saveDialog

        title: translate.tr("k_save_file")
        nameFilters: ["Patient toml (*.toml)", "Patient xslx (*.xlsx)"]
        onAccepted: {
            mainBridge.save_file(selectedFile);
        }
        fileMode: FileDialog.SaveFile
    }

    menuBar: MenuBar {
        Menu {
            title: translate.tr("k_file")

            MenuItem {
                text: translate.tr("k_save")
                onTriggered: {
                    saveDialog.open();
                }
            }

            MenuItem {
                text: translate.tr("k_open_file")
                onTriggered: {
                    openDialog.open();
                }
            }

            MenuItem {
                text: translate.tr("k_create_patient")
                onTriggered: {
                    patientLoader.source = "CreatePatient.qml";
                }
            }

            MenuItem {
                text: translate.tr("k_close_file")
                onTriggered: {
                    mainBridge.close_file();
                }
            }

            MenuItem {
                text: translate.tr("k_print")
                onTriggered: {
                    mainBridge.print_file();
                }
            }

            MenuItem {
                text: translate.tr("k_quit")
                onTriggered: {
                    mainBridge.exit();
                }
            }

        }

        Menu {
            title: translate.tr("k_settings")

            MenuItem {
                // Implement Settings Submenu functionality

                text: translate.tr("k_settings")
                onTriggered: {
                }
            }

        }

        Menu {
            title: translate.tr("k_help")

            MenuItem {
                // Implement Help Page functionality

                text: translate.tr("k_help_page")
                onTriggered: {
                }
            }

            MenuItem {
                // Implement About Page functionality

                text: translate.tr("k_about")
                onTriggered: {
                }
            }

        }

    }

}
