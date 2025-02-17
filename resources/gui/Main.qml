import QtQuick 2.15
import Qt.labs.platform 1.1
import QtQuick.Controls 2.15
// import QtQuick.Dialogs 1.3
import QtQuick.Layouts 1.15

// TODO fix main content layout
ApplicationWindow {
    id: mainWindow

    visible: true
    width: 800
    height: 600
    title: "Cadicalc"

    Rectangle {
        id: mainContent

        width: parent.width
        height: parent.height - 100

        Loader {
            id: patientLoader

            width: parent.width
            height: parent.height
            anchors.top: parent.top
            anchors.bottom: buttonBar.top
            source: "PatientInfo.qml"
        }

        Rectangle {
            id: buttonBar

            color: "lightgrey"
            anchors.bottom: parent.bottom
            width: parent.width
            height: parent.width > 400 ? 50 : 150

            GridLayout {
                id: buttonGrid

                anchors.fill: parent
                columns: parent.width > 400 ? 5 : 1
                rows: parent.width > 400 ? 1 : 5

                Button {
                    Layout.fillWidth: true
                    Layout.fillHeight: true
                    text: translate.tr("k_patient_info")
                    onClicked: {
                        patientLoader.source = "PatientInfo.qml";
                    }
                }

                Button {
                    Layout.fillWidth: true
                    Layout.fillHeight: true
                    text: translate.phrase("k_p_patient_data")
                    onClicked: {
                        patientLoader.source = "PatientTable.qml";
                    }
                }

                Button {
                    Layout.fillWidth: true
                    Layout.fillHeight: true
                    text: translate.phrase("k_p_graph")
                    onClicked: {
                        patientLoader.setSource("RadarCanvas.qml", {
                            values: [1, 1.2, 0.8]
                        })
                    }
                }

                Button {
                    Layout.fillWidth: true
                    Layout.fillHeight: true
                    text: translate.phrase("k_p_clinical_data")
                    onClicked: {
                        patientLoader.source = "Table.qml";
                    }
                }

                Button {
                    Layout.fillWidth: true
                    Layout.fillHeight: true
                    text: translate.tr("k_rules")
                    onClicked: {
                        patientLoader.source = "Rules.qml";
                    }
                }

            }

        }

    }

    LogConsole {
        id: logConsole

        anchors.bottom: parent.bottom
        anchors.top: mainContent.bottom
        anchors.topMargin: 10
        width: mainWindow.width
    }

    FileDialog {
        id: openDialog

        title: translate.tr("k_open_file")
        nameFilters: ["Patient toml (*.toml)", "Patient xslx (*.xlsx)"]
        onAccepted: {
            mainBridge.load_file(openDialog.file);
        }
        
    }

    FileDialog {
        id: saveDialog

        title: translate.tr("k_save_file")
        nameFilters: ["Patient toml (*.toml)", "Patient xslx (*.xlsx)"]
        onAccepted: {
            mainBridge.save_file(saveDialog.file);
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
