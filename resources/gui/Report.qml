pragma ComponentBehavior: Bound
import Gui 1.0
import Cadicalc 1.0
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
                id: addSectionButton
                objectName: "addSectionButton"
                text: translate.tr("k_add_section")
                onClicked: {
                    report.createSection();
                }
            }

        }        
          ListView {
            id: sectionsListView
            objectName: "sectionsListView"
            Layout.fillWidth: true
            Layout.fillHeight: true
            spacing: Style.defaultPadding
            model: listModel
            clip: true
            
            // Only enable scrolling when content doesn't fit
            interactive: contentHeight > height
            
            // Only allow vertical scrolling
            flickableDirection: Flickable.VerticalFlick
            
            // Prevent over-scrolling that might interfere with drag
            boundsBehavior: Flickable.StopAtBounds
              // Disable momentum for more precise control
            flickDeceleration: 5000
            maximumFlickVelocity: 2000
              
            delegate: Section {
                required property var modelData
                required property var model
                
                width: sectionsListView.width || 400  // Fallback width if ListView width is undefined
                height: 200  // Default height for resizable sections
                
                sectionId: modelData.sectionId
                sectionName: modelData.sectionName || ""
                sectionType: modelData.sectionType || "graph"
                
                // Enable deletion by passing the section ID
                onDeleteRequested: function(id) {
                    report.deleteSection(id);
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
            spacing: Style.defaultPadding

            RowLayout {
                Layout.fillWidth: true
                spacing: Style.defaultPadding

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
                    text: translate.tr("k_select_parameters")
                    onClicked: selectParametersPopup.open()
                }

                Item {
                    Layout.fillWidth: true
                }
            }
            ScrollView {
                Layout.fillWidth: true
                Layout.fillHeight: true
                visible: selectedParameters.length > 0
                clip: true

                Flow {
                    width: parent.width
                    spacing: 5
                    Repeater {
                        model: selectedParameters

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
                                    var index = selectedParameters.indexOf(modelData);
                                    if (index !== -1) {
                                        selectedParameters.splice(index, 1);
                                        selectedParametersChanged();
                                    }
                                }
                            }
                        }
                    }
                }
            }
            
            // Graph display area
            Rectangle {
                Layout.fillWidth: true
                Layout.fillHeight: true
                Layout.minimumHeight: 200
                color: "transparent"
                border.color: Style.borderColor
                border.width: selectedParameters.length > 0 ? 1 : 0
                visible: selectedParameters.length > 0
                  Loader {
                    id: graphLoader
                    anchors.fill: parent
                    anchors.margins: 5
                    
                    property var graphParameters: selectedParameters
                    
                    sourceComponent: {
                        if (selectedParameters.length === 0) return null;
                        
                        switch(graphTypeSelector.currentText) {
                            case "Bar": return horizontalBarGraph;
                            case "Radar": return radarCanvas;
                            case "Gauge": return gaugeCanvas;
                            case "TrafficLight": return trafficLightCanvas;
                            default: return null;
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
                    text: translate.tr("k_select_parameters_for_graph")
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
                            required property var modelData
                            width: parametersListView.width

                            contentItem: CheckBox {
                                id: checkBox
                                text: modelData
                                checked: selectedParameters.indexOf(modelData) !== -1
                                onCheckedChanged: {
                                    if (checked) {
                                        if (selectedParameters.indexOf(modelData) === -1) {
                                            selectedParameters.push(modelData);
                                            // Trigger UI update
                                            selectedParametersChanged();
                                        }
                                    } else {
                                        var index = selectedParameters.indexOf(modelData);
                                        if (index !== -1) {
                                            selectedParameters.splice(index, 1);
                                            // Trigger UI update
                                            selectedParametersChanged();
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
                        text: translate.tr("k_close")
                        onClicked: selectParametersPopup.close()
                    }
                }
            }
        }
    }
    component Section: Rectangle {
        id: reportSection
        
        property var sectionId: undefined
        property string sectionName: ""
        property string sectionType: "graph"
        
        // Signal for deletion
        signal deleteRequested(var id)
        
        height: 200
        color: Style.backgroundColor
        border.color: Style.borderColor
        border.width: 1        // Bottom resize handle 
        Rectangle {
            id: bottomResizeHandle
            width: parent.width
            height: 8
            anchors.bottom: parent.bottom
            anchors.left: parent.left
            anchors.right: parent.right
            color: "transparent"
            z: 10  // Ensure handle is on top
            
            Rectangle {
                width: 50
                height: 3
                anchors.centerIn: parent
                color: Style.borderColor
                opacity: bottomResizeArea.containsMouse ? 0.8 : 0.4
                radius: 1
            }
            
            MouseArea {
                id: bottomResizeArea
                anchors.fill: parent
                hoverEnabled: true
                cursorShape: Qt.SizeVerCursor
                preventStealing: true
                propagateComposedEvents: false  // Don't propagate events to parent
                
                property real startY: 0
                property real startHeight: 0
                property bool resizing: false
                  onPressed: function(mouse) {
                    mouse.accepted = true;
                    resizing = true;
                    startY = mouse.y;
                    startHeight = reportSection.height;
                    // Temporarily disable ListView scrolling during resize
                    sectionsListView.interactive = false;
                }
                
                onPositionChanged: function(mouse) {
                    if (pressed && resizing) {
                        mouse.accepted = true;
                        var newHeight = startHeight + (mouse.y - startY);
                        if (newHeight >= 150) { // Minimum height
                            reportSection.height = newHeight;
                        }
                    }
                }
                
                onReleased: function(mouse) {
                    mouse.accepted = true;
                    resizing = false;
                    // Re-enable ListView scrolling based on content size
                    sectionsListView.interactive = sectionsListView.contentHeight > sectionsListView.height;
                }
                
                onCanceled: {
                    resizing = false;
                    sectionsListView.interactive = sectionsListView.contentHeight > sectionsListView.height;
                }
            }
        }
        ColumnLayout {
            id: sectionLayout
            anchors.fill: parent
            anchors.margins: Style.defaultMargin
            anchors.bottomMargin: Style.defaultMargin + 8 // Space for bottom resize handle
            spacing: Style.defaultPadding

            RowLayout {
                Layout.fillWidth: true
                Layout.preferredHeight: Style.smallButtonHeight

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
                    Layout.preferredHeight: Style.smallButtonHeight
                    text: abSwitch.state ? "Switch to Graph" : "Switch to Text"
                    onClicked: abSwitch.toggle()
                }

                Item {
                    Layout.fillWidth: true
                }
                CButton {
                    id: deleteSectionButton
                    width: Style.smallButtonHeight
                    height: Style.smallButtonHeight
                    
                    text: "×"
                    font.pixelSize: 18
                    font.bold: true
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
                            anchors.margins: Style.defaultPadding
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
                    Layout.preferredWidth: 50
                    Layout.preferredHeight: Style.defaultButtonHeight
                    text: "×"
                    font.pixelSize: 18
                    font.bold: true
                    onClicked: report.deleteSection(textSection)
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

    // Graph Components
    Component {
        id: horizontalBarGraph

        ScrollView {
            id: barGraphScrollView
            anchors.fill: parent
            clip: true

            Item {
                width: barGraphScrollView.width
                implicitHeight: barColumnLayout.implicitHeight + 40

                ColumnLayout {
                    id: barColumnLayout
                    anchors.left: parent.left
                    anchors.right: parent.right
                    anchors.top: parent.top
                    anchors.margins: 20
                    spacing: 20
                    Repeater {
                        model: {
                            // Access the graphParameters from the loader
                            var loader = barGraphScrollView.parent.parent;
                            var params = loader.graphParameters || [];
                            return getParameterData(params);
                        }
                        delegate: Rectangle {
                            Layout.fillWidth: true
                            Layout.minimumHeight: 100
                            Layout.preferredHeight: 100
                            color: "transparent"
                            RBarGraph {
                                anchors.fill: parent
                                anchors.margins: 10
                                title: modelData ? (modelData.param || "") : ""
                                value: modelData ? (modelData.currentValue || 0) : 0
                                minValue: modelData ? (modelData.lowerBound || 0) : 0
                                maxValue: modelData ? (modelData.upperBound || 1) : 1
                                color: modelData && modelData.isWithinBounds ? "green" : "red"
                            }
                        }
                    }
                }
            }
        }
    }    Component {
        id: radarCanvas

        Rectangle {
            anchors.fill: parent
            clip: true
            color: "transparent"

            RadarCanvas {
                anchors.fill: parent
                anchors.margins: 10
                values: {
                    // Access parameters from the loader
                    var loader = parent.parent;
                    var params = loader.graphParameters || [];
                    var data = getParameterData(params);
                    if (!data || data.length === 0) return [];
                    return data.map((item) => {
                        return item.currentValue !== undefined ? item.currentValue : 0.5;
                    });
                }
                labels: {
                    // Access parameters from the loader
                    var loader = parent.parent;
                    var params = loader.graphParameters || [];
                    var data = getParameterData(params);
                    if (!data || data.length === 0) return [];
                    return data.map((item) => item.param || "");
                }
            }
        }
    }
    Component {
        id: gaugeCanvas

        ScrollView {
            anchors.fill: parent
            clip: true

            Item {
                width: parent.width
                implicitHeight: gaugeColumnLayout.implicitHeight + 40

                ColumnLayout {
                    id: gaugeColumnLayout
                    anchors.left: parent.left
                    anchors.right: parent.right
                    anchors.top: parent.top
                    anchors.margins: 20
                    spacing: 20

                    Repeater {
                        model: {
                            var loader = gaugeColumnLayout.parent.parent.parent;
                            var params = loader.graphParameters || [];
                            return getParameterData(params);
                        }
                        
                        delegate: Rectangle {
                            Layout.fillWidth: true
                            Layout.minimumHeight: 150
                            Layout.preferredHeight: 150
                            color: "transparent"

                            GaugeGraph {
                                anchors.fill: parent
                                anchors.margins: 10
                                title: modelData ? (modelData.param || "") : ""
                                value: modelData ? (modelData.currentValue || 0) : 0
                                minValue: modelData ? (modelData.lowerBound || 0) : 0
                                maxValue: modelData ? (modelData.upperBound || 1) : 1
                            }
                        }
                    }
                }
            }
        }
    }
    Component {
        id: trafficLightCanvas

        ScrollView {
            anchors.fill: parent
            clip: true

            Item {
                width: parent.width
                implicitHeight: trafficLightColumnLayout.implicitHeight + 40

                ColumnLayout {
                    id: trafficLightColumnLayout
                    anchors.left: parent.left
                    anchors.right: parent.right
                    anchors.top: parent.top
                    anchors.margins: 20
                    spacing: 20

                    Repeater {
                        model: {
                            var loader = trafficLightColumnLayout.parent.parent.parent;
                            var params = loader.graphParameters || [];
                            return getParameterData(params);
                        }
                        
                        delegate: Rectangle {
                            Layout.fillWidth: true
                            Layout.minimumHeight: 150
                            Layout.preferredHeight: 150
                            color: "transparent"

                            TrafficLight {
                                anchors.fill: parent
                                anchors.margins: 10
                                title: modelData ? (modelData.param || "") : ""
                                value: modelData ? (modelData.currentValue || 0) : 0
                                goodThreshold: modelData ? (modelData.upperBound || 0.8) : 0.8
                                acceptableThreshold: modelData ? (modelData.lowerBound || 0.6) : 0.6
                            }
                        }
                    }
                }
            }
        }
    }

    // Function to get parameter data (similar to Graph.qml)
    function getParameterData(keys) {
        if (!patientDataModel || !keys || keys.length === 0) return [];
        var data = patientDataModel.get_graph_data(keys);
        console.log("Report.qml - getParameterData called with keys:", JSON.stringify(keys));
        console.log("Report.qml - returned data:", JSON.stringify(data));
        return data || [];
    }

}