import QtQuick 2.15
import QtQuick.Controls 2.15
import QtQuick.Dialogs
import QtQuick.Layouts 2.15

// TODO fix main content layout
ApplicationWindow {
    id: mainWindow

    function showCreatePatient() {
        patientLoader.source = "CreatePatient.qml";
        patientLoader.onLoaded = function() {
            if (patientLoader.item && patientLoader.item.patientCreated)
                patientLoader.item.patientCreated.connect(function(success) {
                console.log("Patient created: " + success);
                patientLoader.source = "PatientInfo.qml";
            });

        };
    }

    visible: true
    width: 800
    height: 600
    title: "Cadicalc"

    Rectangle {
        id: mainContent

        anchors.left: parent.left
        anchors.right: parent.right
        anchors.top: parent.top
        height: Math.max(parent.height - logConsole.height, 100)

        Loader {
            id: patientLoader

            objectName: "patientLoader"
            anchors.left: parent.left
            anchors.right: parent.right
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
                    id: patientInfoButton

                    objectName: "patientInfoButton"
                    Layout.fillWidth: true
                    Layout.fillHeight: true
                    onClicked: {
                        patientLoader.source = "PatientInfo.qml";
                    }

                    TText {
                        anchors.centerIn: parent
                        key: "k_patient_info"
                    }

                }

                // Either load the patient info button or the create patient button
                // depending whether a patient is loaded or not
                Button {
                    id: patientTableButton

                    visible: patientDataModel.is_loaded
                    Layout.fillWidth: true
                    Layout.fillHeight: true
                    onClicked: {
                        patientLoader.source = "PatientTable.qml";
                    }

                    TText {
                        anchors.centerIn: parent
                        key: "k_patient_data"
                    }

                }

                Button {
                    // Use Connections to handle the loaded signal instead of assigning to onLoaded

                    id: createPatientButton

                    Layout.fillWidth: true
                    Layout.fillHeight: true
                    visible: !patientDataModel.is_loaded
                    onClicked: {
                        patientLoader.source = "CreatePatient.qml";
                    }

                    Connections {
                        target: patientLoader
                        onLoaded: {
                            if (patientLoader.item && patientLoader.item.patientCreated)
                                patientLoader.item.patientCreated.connect(function() {
                                patientLoader.source = "PatientInfo.qml";
                            });

                        }
                    }

                    TText {
                        anchors.centerIn: parent
                        key: "k_create_patient"
                    }

                }

                Button {
                    id: graphButton

                    Layout.fillWidth: true
                    Layout.fillHeight: true
                    onClicked: {
                        patientLoader.source = "Graph.qml";
                    }

                    TText {
                        anchors.centerIn: parent
                        key: "k_graph"
                    }

                }

                Button {
                    id: clinicalDataButton

                    objectName: "clinicalDataButton"
                    Layout.fillWidth: true
                    Layout.fillHeight: true
                    onClicked: {
                        tableModel.load_resource("data/clinical_data");
                        patientLoader.source = "Table.qml";
                    }

                    TText {
                        anchors.centerIn: parent
                        key: "k_clinical_data"
                    }

                }

                Button {
                    id: rulesButton

                    Layout.fillWidth: true
                    Layout.fillHeight: true
                    onClicked: {
                        patientLoader.source = "Rules.qml";
                    }

                    TText {
                        anchors.centerIn: parent
                        key: "k_rules"
                    }

                }

            }

        }

    }

    LogConsole {
        // visible: false

        id: logConsole

        anchors.bottom: parent.bottom
        // anchors.topMargin: 10
        height: 0
        width: mainWindow.width
    }

    FileDialog {
        id: openDialog

        title: translate.tr("k_open_file")
        nameFilters: ["Patient toml (*.toml)", "Patient xslx (*.xlsx)"]
        onAccepted: {
            mainBridge.load_file(openDialog.selectedFile);
        }

        Connections {
            function onLanguageChanged() {
                openDialog.title = translate.tr("k_open_file");
            }

            target: translate
        }

    }

    FileDialog {
        id: saveDialog

        title: translate.tr("k_save_file")
        nameFilters: ["Patient toml (*.toml)", "Patient xslx (*.xlsx)"]
        onAccepted: {
            mainBridge.save_file(saveDialog.selectedFile);
        }
        fileMode: FileDialog.SaveFile

        Connections {
            function onLanguageChanged() {
                openDialog.title = translate.tr("k_save_file");
            }

            target: translate
        }

    }

    SelectLanguage {
        id: selectLanguageButton

        objectName: "selectLanguageButton"
        anchors.right: parent.right
        anchors.top: parent.top
        width: 50
        height: 50
    }

    menuBar: MenuBar {
        Menu {
            id: fileMenu

            title: translate.tr("k_file")

            Connections {
                function onLanguageChanged() {
                    fileMenu.title = translate.tr("k_file");
                }

                target: translate
            }

            MenuItem {
                onTriggered: {
                    saveDialog.open();
                }

                TText {
                    anchors.centerIn: parent
                    key: "k_save_file"
                }

            }

            MenuItem {
                onTriggered: {
                    openDialog.open();
                }

                TText {
                    anchors.centerIn: parent
                    key: "k_open_file"
                }

            }

            MenuItem {
                onTriggered: {
                    mainWindow.showCreatePatient();
                }

                TText {
                    anchors.centerIn: parent
                    key: "k_create_patient"
                }

            }

            MenuItem {
                onTriggered: {
                    mainBridge.close_file();
                }

                TText {
                    anchors.centerIn: parent
                    key: "k_close_file"
                }

            }

            MenuItem {
                onTriggered: {
                    mainBridge.print_file();
                }

                TText {
                    anchors.centerIn: parent
                    key: "k_print"
                }

            }

            MenuItem {
                onTriggered: {
                    mainBridge.exit();
                }

                TText {
                    anchors.centerIn: parent
                    key: "k_quit"
                }

            }

        }

        Menu {
            id: editMenu

            title: translate.tr("k_edit")

            Connections {
                function onLanguageChanged() {
                    editMenu.title = translate.tr("k_edit");
                }

                target: translate
            }

            MenuItem {
                onTriggered: {
                }

                // Implement Settings Submenu functionality
                TText {
                    anchors.centerIn: parent
                    key: "k_settings"
                }

            }

        }

        Menu {
            id: helpMenu

            title: translate.tr("k_help")

            Connections {
                function onLanguageChanged() {
                    helpMenu.title = translate.tr("k_help");
                }

                target: translate
            }

            MenuItem {
                // Implement Help Page functionality

                onTriggered: {
                }

                TText {
                    anchors.centerIn: parent
                    key: "k_help_page"
                }

            }

            MenuItem {
                onTriggered: {
                }

                // Implement About Page functionality
                TText {
                    anchors.centerIn: parent
                    key: "k_about"
                }

            }

        }

    }

}
