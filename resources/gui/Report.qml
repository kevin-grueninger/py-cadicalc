pragma ComponentBehavior: Bound
import Gui 1.0
import QtQuick 2.15
import QtQuick.Controls 2.15
import QtQuick.Layouts 1.15

Rectangle {
    id: report

    property alias graphListModel: listModel

    ListModel {
        id: listModel
    }

    function deleteSection(sectionId) {
        for (let i = 0; i < listModel.count; i++) {
            let item = listModel.get(i);
            if (item.sectionId === sectionId) {
                listModel.remove(i);
                return;
            }
        }
    }

    function createSection() {
        const newSection = {
            sectionId: Date.now() + Math.random(),
            sectionName: "",
            sectionType: "graph"
        };
        listModel.append(newSection);
    }

    ColumnLayout {
        id: addGraphSection

        anchors.fill: parent
        anchors.margins: Style.defaultMargin

        RowLayout {
            Layout.fillWidth: true

            CButton {
                id: createReportButton
                text: "Create Report"
                
                onClicked: {
                    report.createSection();
                }
            }

        }        ListView {
            id: sectionsListView
            Layout.fillWidth: true
            Layout.fillHeight: true
            spacing: Style.defaultSpacing
            model: listModel
            clip: true

            delegate: Section {
                required property var model
                
                width: sectionsListView.width
                height: sectionHeight
                
                property int sectionHeight: 200 // Default height, can be resized
                
                sectionId: model.sectionId
                sectionName: model.sectionName || ""
                sectionType: model.sectionType || "graph"
                
                // Enable deletion by passing the section ID
                onDeleteRequested: function(id) {
                    report.deleteSection(id);
                }
                
                // Handle height changes for resizing
                onHeightChanged: {
                    if (height !== sectionHeight) {
                        sectionHeight = height;
                    }
                }
            }
        }
    }

    component GraphDummy: ContentRect {
        fillParentWidth: false
        color: "red"

        Loader {
            id: graphLoader
            anchors.fill: parent
            sourceComponent: GraphSelector{}
        }
    }

    component GraphSelector: ContentRect {
        id: graphSelector

        property var graphList: ["Bar", "Radar", "Gauge", "TrafficLight"]
        property var selectedParameters: []

        fillParentWidth: false

        ColumnLayout {
            anchors.fill: parent
            spacing: Style.defaultSpacing

            RowLayout {
                Layout.fillWidth: true
                spacing: Style.defaultSpacing

                CComboBox {
                    id: graphTypeSelector
                    Layout.preferredWidth: 200
                    model: graphSelector.graphList
                    currentIndex: 0
                    onCurrentIndexChanged: {
                        console.log("Selected graph type:", graphTypeSelector.currentText);
                    }
                }

                CButton {
                    id: selectParametersButton
                    Layout.preferredWidth: 150
                    text: "Select Parameters"
                    onClicked: selectParametersPopup.open()
                }

                Item {
                    Layout.fillWidth: true
                }

                CButton {
                    id: deleteGraphButton
                    Layout.preferredWidth: 50
                    text: "Delete"
                }
            }

            ScrollView {
                Layout.fillWidth: true
                Layout.fillHeight: true
                visible: graphSelector.selectedParameters.length > 0

                Flow {
                    width: parent.width
                    spacing: 5

                    Repeater {
                        model: graphSelector.selectedParameters

                        delegate: Rectangle {
                            width: paramText.implicitWidth + 16
                            height: 24
                            color: Style.accentColor
                            radius: 12
                            border.color: Style.borderColor
                            border.width: 1

                            Text {
                                id: paramText
                                anchors.centerIn: parent
                                text: modelData
                                font.pixelSize: 10
                                color: "white"
                            }

                            MouseArea {
                                anchors.fill: parent
                                onClicked: {
                                    var index = graphSelector.selectedParameters.indexOf(modelData);
                                    if (index !== -1) {
                                        graphSelector.selectedParameters.splice(index, 1);
                                    }
                                }
                            }
                        }
                    }
                }
            }
        }
        Popup {
            id: selectParametersPopup
            modal: true
            closePolicy: Popup.CloseOnPressOutside | Popup.CloseOnEscape
            width: 400
            height: 400
            x: selectParametersButton.x
            y: selectParametersButton.y + selectParametersButton.height + 5

            contentItem: ColumnLayout {
                spacing: 10

                Text {
                    Layout.fillWidth: true
                    text: "Select Parameters for Graph"
                    font.bold: true
                    horizontalAlignment: Text.AlignHCenter
                }

                ScrollView {
                    Layout.fillWidth: true
                    Layout.fillHeight: true
                    clip: true
                    ListView {
                        id: parametersListView
                        model: mainBridge ? mainBridge.get_patient_keys() : []
                        spacing: 5
                        clip: true
                        implicitHeight: contentHeight

                        delegate: ItemDelegate {
                            width: parametersListView.width

                            contentItem: CheckBox {
                                id: checkBox
                                text: modelData
                                checked: graphSelector.selectedParameters.indexOf(modelData) !== -1
                                onCheckedChanged: {
                                    if (checked) {
                                        if (graphSelector.selectedParameters.indexOf(modelData) === -1) {
                                            graphSelector.selectedParameters.push(modelData);
                                        }
                                    } else {
                                        var index = graphSelector.selectedParameters.indexOf(modelData);
                                        if (index !== -1) {
                                            graphSelector.selectedParameters.splice(index, 1);
                                        }
                                    }
                                }
                            }
                        }
                    }
                }

                RowLayout {
                    Layout.fillWidth: true

                    Item {
                        Layout.fillWidth: true
                    }

                    CButton {
                        text: "Close"
                        onClicked: selectParametersPopup.close()
                    }
                }
            }
        }
    }    component Section: Rectangle {
        id: reportSection
        
        property var sectionId
        property string sectionName
        property string sectionType
        
        // Signal for deletion
        signal deleteRequested(var id)
        
        height: 200
        color: Style.backgroundColor
        border.color: Style.borderColor
        border.width: 1

        // Resize handle in bottom-right corner
        Rectangle {
            id: resizeHandle
            width: 15
            height: 15
            anchors.right: parent.right
            anchors.bottom: parent.bottom
            color: Style.borderColor
            opacity: resizeArea.containsMouse ? 0.8 : 0.5
            
            Rectangle {
                width: 8
                height: 2
                anchors.centerIn: parent
                color: Style.textColor
            }
            Rectangle {
                width: 2
                height: 8
                anchors.centerIn: parent
                color: Style.textColor
            }
            
            MouseArea {
                id: resizeArea
                anchors.fill: parent
                hoverEnabled: true
                cursorShape: Qt.SizeFDiagCursor
                
                property real startY: 0
                property real startHeight: 0
                
                onPressed: function(mouse) {
                    startY = mouse.y;
                    startHeight = reportSection.height;
                }
                
                onPositionChanged: function(mouse) {
                    if (pressed) {
                        var newHeight = startHeight + (mouse.y - startY);
                        if (newHeight >= 150) { // Minimum height
                            reportSection.height = newHeight;
                        }
                    }
                }
            }
        }

        ColumnLayout {
            id: sectionLayout
            anchors.fill: parent
            anchors.margins: Style.defaultMargin
            anchors.bottomMargin: Style.defaultMargin + 15 // Space for resize handle
            spacing: Style.defaultSpacing

            RowLayout {
                Layout.fillWidth: true
                Layout.preferredHeight: Style.defaultButtonHeight

                CTextField {
                    id: sectionNameField
                    Layout.preferredWidth: 200
                    placeholderText: "Section Name"
                    text: reportSection.sectionName
                    onTextChanged: {
                        reportSection.sectionName = text;
                        // Update the model
                        for (let i = 0; i < listModel.count; i++) {
                            let item = listModel.get(i);
                            if (item.sectionId === reportSection.sectionId) {
                                listModel.setProperty(i, "sectionName", text);
                                break;
                            }
                        }
                    }
                }

                CButton {
                    id: toggleSectionTypeButton
                    Layout.preferredWidth: 120
                    Layout.preferredHeight: Style.defaultButtonHeight
                    text: abSwitch.state ? "Switch to Graph" : "Switch to Text"
                    onClicked: abSwitch.toggle()
                }

                Item {
                    Layout.fillWidth: true
                }                CButton {
                    id: deleteSectionButton
                    Layout.preferredWidth: 100
                    Layout.preferredHeight: Style.defaultButtonHeight
                    text: "Delete Section"
                    onClicked: {
                        reportSection.deleteRequested(reportSection.sectionId);
                    }
                }
            }

            ABSwitch {
                id: abSwitch
                Layout.fillWidth: true
                Layout.fillHeight: true
                
                component_a: GraphSelector {}
                component_b: Component {
                    Rectangle {
                        color: "transparent"
                        
                        CTextField {
                            anchors.fill: parent
                            anchors.margins: Style.defaultSpacing
                            placeholderText: "Enter text content here..."
                            wrapMode: Text.Wrap
                        }
                    }
                }
            }
        }
    }

    component TextSection: Rectangle {
        id: textSection
        height: 150
        color: Style.backgroundColor
        border.color: Style.borderColor
        border.width: 1

        ColumnLayout {
            id: textSectionLayout
            anchors.fill: parent
            anchors.margins: Style.defaultMargin
            spacing: Style.defaultSpacing

            RowLayout {
                Layout.fillWidth: true
                Layout.preferredHeight: Style.defaultButtonHeight

                CTextField {
                    id: textSectionNameField
                    Layout.preferredWidth: 200
                    placeholderText: "Text Section Name"
                }

                Item {
                    Layout.fillWidth: true
                }

                CButton {
                    id: deleteTextSectionButton
                    Layout.preferredWidth: 100
                    Layout.preferredHeight: Style.defaultButtonHeight
                    onClicked: report.deleteSection(textSection)
                    text: "Delete Section"
                }
            }

            CTextField {
                id: textContentField
                Layout.fillWidth: true
                Layout.fillHeight: true
                placeholderText: "Enter text content here..."
            }
        }
    }

}
