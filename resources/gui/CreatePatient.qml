// Dialog for creating a new patient

import Cadicalc 1.0
import QtQuick 2.15
import QtQuick.Controls 2.15
import QtQuick.Layouts 2.15

ScrollView {
    id: createPatientDialog

    // Property to store the draft patient data
    property var patientData: ({
    })
    // Track row heights for different components
    property var componentHeights: ({
        "default": 40,
        "k_drugs": 100,
        "k_diuretics": 150,
        "k_statins": 150,
        "k_cholesterol": 100,
        "k_blood_pressure": 80
    })

    signal patientCreated(bool success) // Signal to notify when a patient is created

    // Method to update a specific field in the patient data
    function updatePatientField(fieldName, fieldValue) {
        // Store the value directly using the field name as the key
        if (typeof fieldName === "string")
            patientData[fieldName] = fieldValue;

    }

    // Set proper scroll policies
    ScrollBar.vertical.policy: ScrollBar.AlwaysOn
    ScrollBar.horizontal.policy: ScrollBar.AsNeeded
    clip: true
    anchors.fill: parent

    Item {
        width: createPatientDialog.width - 20 // Account for scroll bar
        // Total height calculation - will expand based on content
        implicitHeight: mainLayout.implicitHeight

        ColumnLayout {
            id: mainLayout

            width: parent.width
            spacing: 20

            TText {
                key: "k_create_patient"
                font.pixelSize: 20
                Layout.alignment: Qt.AlignHCenter
                Layout.topMargin: 20
                Layout.bottomMargin: 10
            }

            // Patient Information Section
            Item {
                id: patientInfoSection

                Layout.fillWidth: true
                Layout.leftMargin: 20
                Layout.rightMargin: 20
                Layout.topMargin: 10
                implicitHeight: patientInfoColumn.implicitHeight + 20

                ColumnLayout {
                    id: patientInfoColumn

                    width: parent.width
                    spacing: 15

                    TText {
                        key: "k_patient_info"
                        font.pixelSize: 16
                        font.bold: true
                        Layout.bottomMargin: 10
                    }

                    // Using Repeater for patient fields
                    Repeater {
                        model: createPatientBridge.get_patient_fields()

                        Item {
                            width: parent.width
                            height: fieldValueRow.height + 20 // Dynamic height based on the component
                            Layout.fillWidth: true

                            TText {
                                id: fieldLabel

                                key: modelData
                                anchors.left: parent.left
                                anchors.verticalCenter: parent.verticalCenter
                                width: 150
                            }

                            // Use TableRow component with proper type information from bridge
                            TableRow {
                                id: fieldValueRow

                                anchors.left: fieldLabel.right
                                anchors.right: parent.right
                                anchors.leftMargin: 10
                                anchors.verticalCenter: parent.verticalCenter
                                name: modelData
                                height: componentHeights[modelData] || componentHeights["default"]
                                value: {
                                    var typeInfo = createPatientBridge.get_field_type_info(modelData);
                                    console.log("Field: " + modelData + " returned type info: " + JSON.stringify(typeInfo));
                                    return typeInfo;
                                }
                                onTableRowChanged: function(newValue) {
                                    updatePatientField(modelData, newValue);
                                }
                            }

                            Rectangle {
                                width: parent.width
                                height: 1
                                color: "#E0E0E0"
                                anchors.bottom: parent.bottom
                            }

                        }

                    }

                }

            }

            // Separator
            Rectangle {
                Layout.fillWidth: true
                Layout.leftMargin: 20
                Layout.rightMargin: 20
                height: 1
                color: "#CCCCCC"
            }

            // Medical Information Section
            Item {
                id: medicalInfoSection

                Layout.fillWidth: true
                Layout.leftMargin: 20
                Layout.rightMargin: 20
                Layout.topMargin: 10
                implicitHeight: medicalInfoColumn.implicitHeight + 20

                ColumnLayout {
                    id: medicalInfoColumn

                    width: parent.width
                    spacing: 15

                    TText {
                        key: "k_medical_info"
                        font.pixelSize: 16
                        font.bold: true
                        Layout.bottomMargin: 10
                    }

                    // Using Repeater for medical fields
                    Repeater {
                        model: createPatientBridge.get_medical_fields()

                        Item {
                            id: medFieldItem

                            width: parent.width
                            // Allow dynamic height with buffer space
                            height: medFieldValueRow.height + 20
                            Layout.fillWidth: true

                            TText {
                                id: medFieldLabel

                                key: modelData
                                anchors.left: parent.left
                                anchors.verticalCenter: parent.verticalCenter
                                width: 150
                            }

                            // Use TableRow component with appropriate type
                            TableRow {
                                id: medFieldValueRow

                                anchors.left: medFieldLabel.right
                                anchors.right: parent.right
                                anchors.leftMargin: 10
                                anchors.verticalCenter: parent.verticalCenter
                                name: modelData
                                // Set initial height based on component type
                                height: componentHeights[modelData] || componentHeights["default"]
                                // Use the bridge to get the proper type information
                                value: {
                                    var typeInfo = createPatientBridge.get_field_type_info(modelData);
                                    return typeInfo;
                                }
                                // Handle value changes
                                onTableRowChanged: function(newValue) {
                                    updatePatientField(modelData, newValue);
                                }
                                // Properly update height when component is loaded
                                Component.onCompleted: {
                                    // Set parent item height based on the actual component height
                                    if (height > (componentHeights[modelData] || componentHeights["default"]))
                                        medFieldItem.height = height + 20;

                                }
                            }

                            Rectangle {
                                width: parent.width
                                height: 1
                                color: "#E0E0E0"
                                anchors.bottom: parent.bottom
                            }

                        }

                    }

                }

            }

            // Bottom spacer and buttons
            Item {
                Layout.fillWidth: true
                height: 70

                RowLayout {
                    anchors.right: parent.right
                    anchors.rightMargin: 20
                    anchors.verticalCenter: parent.verticalCenter
                    spacing: 20

                    Button {
                        id: cancelButton

                        implicitWidth: cancelText.implicitWidth + 40 // Add padding around the text
                        implicitHeight: cancelText.implicitHeight + 20
                        onClicked: {
                            patientCreated(false);
                        }

                        TText {
                            id: cancelText

                            key: "k_cancel"
                            anchors.centerIn: parent
                        }

                    }

                    Button {
                        id: acceptButton

                        implicitWidth: acceptText.implicitWidth + 40 // Add padding around the text
                        implicitHeight: acceptText.implicitHeight + 20
                        onClicked: {
                            createPatientBridge.create_patient(patientData);
                            patientCreated(true);
                        }

                        TText {
                            id: acceptText

                            key: "k_accept"
                            anchors.centerIn: parent
                        }

                    }

                }

            }

        }

    }

}
