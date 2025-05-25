import Gui 1.0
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

        color: Style.backgroundColor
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

            color: Style.panel.backgroundColor
            border.color: Style.panel.borderColor
            border.width: Style.panel.borderWidth
            radius: Style.panel.borderRadius
            anchors.bottom: parent.bottom
            width: parent.width
            height: parent.width > 400 ? 50 : 150

            GridLayout {
                id: buttonGrid

                anchors.fill: parent
                columns: parent.width > 400 ? 6 : 1
                rows: parent.width > 400 ? 1 : 6

                Button {
                    id: patientInfoButton

                    objectName: "patientInfoButton"
                    Layout.fillWidth: true
                    Layout.fillHeight: true
                    onClicked: {
                        patientLoader.source = "PatientInfo.qml";
                    }

                    contentItem: TText {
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

                    contentItem: TText {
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
                        function onLoaded() {
                            if (patientLoader.item && patientLoader.item.patientCreated)
                                patientLoader.item.patientCreated.connect(function() {
                                patientLoader.source = "PatientInfo.qml";
                            });

                        }

                        target: patientLoader
                    }

                    contentItem: TText {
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

                    contentItem: TText {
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

                    contentItem: TText {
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

                    contentItem: TText {
                        anchors.centerIn: parent
                        key: "k_rules"
                    }

                }

                Button {
                    id: reportButton

                    Layout.fillWidth: true
                    Layout.fillHeight: true
                    onClicked: {
                        patientLoader.source = "Report.qml";
                    }

                    contentItem: TText {
                        anchors.centerIn: parent
                        key: "k_report"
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

    menuBar: MenuBar {
        id: mainMenuBar

        Menu {
            id: fileMenu

            title: translate.tr("k_file")

            Connections {
                function onLanguageChanged() {
                    fileMenu.title = translate.tr("k_file");
                }

                target: translate
            }

            CMenuItem {
                textKey: "k_save_file"
                onTriggered: {
                    saveDialog.open();
                }
            }

            CMenuItem {
                textKey: "k_open_file"
                onTriggered: {
                    openDialog.open();
                }
            }

            CMenuItem {
                textKey: "k_create_patient"
                onTriggered: {
                    mainWindow.showCreatePatient();
                }
            }

            CMenuItem {
                textKey: "k_close_file"
                onTriggered: {
                    mainBridge.close_file();
                }
            }

            CMenuItem {
                textKey: "k_print"
                onTriggered: {
                    mainBridge.print_file();
                }
            }

            CMenuItem {
                textKey: "k_export"
                onTriggered: {
                    exportDialog.open();
                }

                SaveDialog {
                    id: exportDialog

                    title: translate.tr("k_export")
                    onAccepted: {
                        mainBridge.export_file(exportDialog.selectedNameFilter.extensions[0], exportDialog.selectedFile);
                    }
                }

            }

            CMenuItem {
                textKey: "k_quit"
                onTriggered: {
                    mainBridge.exit();
                    mainWindow.close();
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

            CMenuItem {
                textKey: "k_settings"
                onTriggered: {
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

            CMenuItem {
                textKey: "k_help_page"
                onTriggered: {
                }
            }

            CMenuItem {
                textKey: "k_about"
                onTriggered: {
                }
            }

            CMenuItem {
                id: languageMenuItem

                contentItem: Item {
                    implicitWidth: 40
                    implicitHeight: 30

                    SelectLanguage {
                        id: selectLanguageButton

                        width: 40
                        height: 30
                        anchors.centerIn: parent
                        objectName: "selectLanguageButton"
                    }

                }

            }

        }

    }

    component SaveDialog: FileDialog {
        id: saveDialog

        nameFilters: ["CSV (*.csv)", "Excel (*.xlsx)", "PDF (*.pdf)"]
        fileMode: FileDialog.SaveFile

        Connections {
            function onLanguageChanged() {
                saveDialog.title = translate.tr("k_export");
            }

            target: translate
        }

    }

}
