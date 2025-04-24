// Dialog for creating a new patient

import QtQuick 2.15
import QtQuick.Controls 2.15
import QtQuick.Layouts 2.15

ScrollView {
    id: createPatientDialog

    property var patient: ({
    })

    function set_parameter(fieldName, value) {
        var fieldName = value.toLowerCase().replace(/\s+/g, "_");
        patient[fieldName] = value;
    }

    anchors.fill: parent

    ColumnLayout {
        id: patientFields

        anchors.fill: parent

        TText {
            key: "k_create_patient"
            font.pixelSize: 20
        }

        ColumnLayout {
            Layout.fillWidth: true
            Layout.fillHeight: true

            TText {
                Layout.fillWidth: true
                Layout.alignment: Qt.AlignHCenter
                key: "k_patient_info"
                font.pixelSize: 16
            }

            GridLayout {
                id: patient_grid

                Layout.fillWidth: true
                Layout.fillHeight: true
                columns: 2
                columnSpacing: 30
                rowSpacing: 10

                Repeater {
                    model: createPatientBridge.get_patient_fields()
                    Layout.fillWidth: true

                    TText {
                        Layout.column: 0
                        Layout.row: model.index
                        width: createPatientDialog.width * 0.2
                        parent: patient_grid
                        key: modelData
                    }

                }

                Repeater {
                    model: createPatientBridge.get_patient_fields()

                    TextField {
                        Layout.column: 1
                        Layout.row: model.index
                        width: createPatientDialog.width * 0.8
                        parent: patient_grid
                        placeholderText: placeholderText = translate.tr("k_enter") + ": " + translate.tr(modelData)
                        onEditingFinished: {
                            set_parameter(modelData, text);
                        }
                        Component.onCompleted: {
                            translate.onLanguageChanged.connect(function() {
                                placeholderText = translate.tr("k_enter") + ": " + translate.tr(modelData);
                            });
                        }
                    }

                }

            }

        }

        Rectangle {
            width: parent.width
            height: 100
            color: "transparent"
        }

        ColumnLayout {
            Layout.fillWidth: true
            Layout.alignment: Qt.AlignHCenter

            TText {
                key: "k_medical_info"
                font.pixelSize: 16
            }

            GridLayout {
                id: data_grid

                Layout.fillWidth: true
                Layout.fillHeight: true
                columns: 2

                Repeater {
                    model: createPatientBridge.get_medical_fields()

                    TText {
                        Layout.column: 0
                        Layout.row: model.index
                        Layout.fillWidth: true
                        Layout.fillHeight: true
                        width: 300
                        parent: data_grid
                        key: modelData
                    }

                }

                Repeater {
                    model: createPatientBridge.get_medical_fields()

                    TextField {
                        Layout.column: 1
                        Layout.row: model.index
                        Layout.fillWidth: true
                        Layout.fillHeight: true
                        width: 300
                        parent: data_grid
                        placeholderText: placeholderText = translate.tr("k_enter") + ": " + translate.tr(modelData)
                        onEditingFinished: {
                            set_parameter(modelData, text);
                        }
                        Component.onCompleted: {
                            translate.onLanguageChanged.connect(function() {
                                placeholderText = translate.tr("k_enter") + ": " + translate.tr(modelData);
                            });
                        }
                    }

                }

            }

        }

        Rectangle {
            width: parent.width
            height: 100
            color: "transparent"
        }

    }

}
