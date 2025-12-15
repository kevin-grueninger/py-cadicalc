import Gui 1.0
import QtQuick 2.15
import QtQuick.Controls 2.15
import QtQuick.Dialogs
import QtQuick.Layouts 2.15

// TODO fix main content layout
ApplicationWindow {
    id: mainWindow

    function showCreatePatient() {
        mainLoader.source = "CreatePatient.qml";
        mainLoader.onLoaded = function() {
            if (mainLoader.item && mainLoader.item.patientCreated)
                mainLoader.item.patientCreated.connect(function(success) {
                console.log("Patient created: " + success);
                mainLoader.source = "PatientInfo.qml";
            });

        };
    }

    visible: true
    width: 1600
    height: 900
    title: "Cadicalc"

    Rectangle {
        id: mainContent

        color: Style.backgroundColor
        anchors.left: parent.left
        anchors.right: parent.right
        anchors.top: parent.top
        height: Math.max(parent.height - logConsole.height, 100)

        Loader {
            id: mainLoader

            objectName: "mainLoader"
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
                columns: parent.width > 400 ? 7 : 1
                rows: parent.width > 400 ? 1 : 7

                Button {
                    id: patientInfoButton

                    objectName: "patientInfoButton"
                    Layout.fillWidth: true
                    Layout.fillHeight: true
                    onClicked: {
                        mainLoader.source = "PatientInfo.qml";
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
                        mainLoader.source = "PatientTable.qml";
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
                        mainLoader.source = "CreatePatient.qml";
                    }

                    Connections {
                        function onLoaded() {
                            if (mainLoader.item && mainLoader.item.patientCreated)
                                mainLoader.item.patientCreated.connect(function() {
                                mainLoader.source = "PatientInfo.qml";
                            });

                        }

                        target: mainLoader
                    }

                    contentItem: TText {
                        anchors.centerIn: parent
                        key: "k_create_patient"
                    }

                }

                // Button {
                //     id: graphButton

                //     Layout.fillWidth: true
                //     Layout.fillHeight: true
                //     onClicked: {
                //         mainLoader.source = "Graph.qml";
                //     }

                //     contentItem: TText {
                //         anchors.centerIn: parent
                //         key: "k_graph"
                //     }

                // }

                Button {
                    id: clinicalDataButton

                    objectName: "clinicalDataButton"
                    Layout.fillWidth: true
                    Layout.fillHeight: true
                    onClicked: {
                        tableModel.load_resource("data/clinical_data");
                        mainLoader.source = "Table.qml";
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
                        mainLoader.source = "Rules.qml";
                    }

                    contentItem: TText {
                        anchors.centerIn: parent
                        key: "k_rules"
                    }

                }

                Button {
                    id: scoreCalculatorButton

                    Layout.fillWidth: true
                    Layout.fillHeight: true
                    onClicked: {
                        mainLoader.source = "ScoreCalculator.qml";
                    }

                    contentItem: TText {
                        anchors.centerIn: parent
                        key: "k_score_calculator"
                    }

                }

                Button {
                    id: scoreManagerButton

                    Layout.fillWidth: true
                    Layout.fillHeight: true
                    onClicked: {
                        mainLoader.source = "ScoreManager.qml";
                    }

                    contentItem: TText {
                        anchors.centerIn: parent
                        key: "k_score_management"
                    }

                }

                Button {
                    id: reportButton
                    objectName: "reportButton"

                    Layout.fillWidth: true
                    Layout.fillHeight: true
                    onClicked: {
                        mainLoader.source = "Report.qml";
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

    OpenFileDialog {
        id: openDialog
        onAccepted: {
            mainBridge.load_file(openDialog.selectedFile);
        }
    }

    SaveFileDialog {
        id: saveDialog
        onAccepted: {
            mainBridge.save_file(saveDialog.selectedFile);
        }
    }

    SaveAsFileDialog {
        id: saveAsDialog
        onAccepted: {
            mainBridge.save_as_file(saveAsDialog.selectedFile);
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
                textKey: "k_save_as"
                onTriggered: {
                    saveAsDialog.open();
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

                ExportFileDialog {
                    id: exportDialog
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

    // File Dialog Components
    component OpenFileDialog: FileDialog {
        id: openFileDialog

        title: translate.tr("k_open_file")
        nameFilters: [
            translate.tr("k_filter_all_patient_files") + " (*.toml *.xlsx *.csv *.zip)",
            translate.tr("k_filter_patient_toml") + " (*.toml)", 
            translate.tr("k_filter_patient_excel") + " (*.xlsx)", 
            translate.tr("k_filter_patient_csv") + " (*.csv)", 
            translate.tr("k_filter_patient_archive") + " (*.zip)",
            translate.tr("k_filter_all_files") + " (*)"
        ]
        defaultSuffix: "toml"
        fileMode: FileDialog.OpenFile

        Connections {
            function onLanguageChanged() {
                openFileDialog.title = translate.tr("k_open_file");
                openFileDialog.nameFilters = [
                    translate.tr("k_filter_all_patient_files") + " (*.toml *.xlsx *.csv *.zip)",
                    translate.tr("k_filter_patient_toml") + " (*.toml)", 
                    translate.tr("k_filter_patient_excel") + " (*.xlsx)", 
                    translate.tr("k_filter_patient_csv") + " (*.csv)", 
                    translate.tr("k_filter_patient_archive") + " (*.zip)",
                    translate.tr("k_filter_all_files") + " (*)"
                ];
            }

            target: translate
        }
    }

    component SaveFileDialog: FileDialog {
        id: saveFileDialog

        title: translate.tr("k_save_file")
        nameFilters: [
            translate.tr("k_filter_patient_toml") + " (*.toml)",
            translate.tr("k_filter_patient_archive") + " (*.zip)",
            translate.tr("k_filter_all_files") + " (*)"
        ]
        defaultSuffix: "toml"
        fileMode: FileDialog.SaveFile

        Connections {
            function onLanguageChanged() {
                saveFileDialog.title = translate.tr("k_save_file");
                saveFileDialog.nameFilters = [
                    translate.tr("k_filter_patient_toml") + " (*.toml)",
                    translate.tr("k_filter_patient_archive") + " (*.zip)",
                    translate.tr("k_filter_all_files") + " (*)"
                ];
            }

            target: translate
        }
    }

    component SaveAsFileDialog: FileDialog {
        id: saveAsFileDialog

        title: translate.tr("k_save_as")
        nameFilters: [
            translate.tr("k_filter_patient_toml") + " (*.toml)",
            translate.tr("k_filter_patient_archive") + " (*.zip)",
            translate.tr("k_filter_all_files") + " (*)"
        ]
        defaultSuffix: "toml"
        fileMode: FileDialog.SaveFile

        Connections {
            function onLanguageChanged() {
                saveAsFileDialog.title = translate.tr("k_save_as");
                saveAsFileDialog.nameFilters = [
                    translate.tr("k_filter_patient_toml") + " (*.toml)",
                    translate.tr("k_filter_patient_archive") + " (*.zip)",
                    translate.tr("k_filter_all_files") + " (*)"
                ];
            }

            target: translate
        }
    }

    component ExportFileDialog: FileDialog {
        id: exportFileDialog

        title: translate.tr("k_export")
        nameFilters: [
            translate.tr("k_filter_all_export_formats") + " (*.csv *.xlsx *.pdf *.zip)",
            translate.tr("k_filter_csv_spreadsheet") + " (*.csv)", 
            translate.tr("k_filter_excel_workbook") + " (*.xlsx)", 
            translate.tr("k_filter_pdf_document") + " (*.pdf)", 
            translate.tr("k_filter_archive") + " (*.zip)"
        ]
        defaultSuffix: "csv"
        fileMode: FileDialog.SaveFile

        Connections {
            function onLanguageChanged() {
                exportFileDialog.title = translate.tr("k_export");
                exportFileDialog.nameFilters = [
                    translate.tr("k_filter_all_export_formats") + " (*.csv *.xlsx *.pdf *.zip)",
                    translate.tr("k_filter_csv_spreadsheet") + " (*.csv)", 
                    translate.tr("k_filter_excel_workbook") + " (*.xlsx)", 
                    translate.tr("k_filter_pdf_document") + " (*.pdf)", 
                    translate.tr("k_filter_archive") + " (*.zip)"
                ];
            }

            target: translate
        }
    }

}
