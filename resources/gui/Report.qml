pragma ComponentBehavior: Bound
import Gui 1.0
import QtQuick 2.15
import QtQuick.Controls 2.15
import QtQuick.Layouts 1.15
import Qt.labs.platform 1.1

Rectangle {
    id: report
    
    property alias graphListModel: listModel
    property string reportTitle: ""
    property string reportAuthor: ""
    property bool isExporting: false

    ListModel {
        id: listModel
    }

    // PDF Export Dialog
    FileDialog {
        id: pdfExportDialog
        title: "Export Report as PDF"
        fileMode: FileDialog.SaveFile
        nameFilters: ["PDF Document (*.pdf)", "All Files (*)"]
        defaultSuffix: "pdf"
        onAccepted: {
            exportToPDF(currentFile);
        }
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

    function exportToPDF(fileUrl) {
        isExporting = true;
        try {
            // Collect all report data
            const reportData = collectReportData();
            
            // Use mainBridge to export to PDF (assumes PDF export functionality exists)
            if (mainBridge && mainBridge.export_report_to_pdf) {
                mainBridge.export_report_to_pdf(JSON.stringify(reportData), fileUrl);
            } else {
                console.warn("PDF export functionality not available");
            }
        } catch (error) {
            console.error("Error exporting to PDF:", error);
        } finally {
            isExporting = false;
        }
    }

    function collectReportData() {
        const sections = [];
        for (let i = 0; i < listModel.count; i++) {
            const section = listModel.get(i);
            sections.push({
                id: section.sectionId,
                name: section.sectionName,
                type: section.sectionType,
                content: getSectionContent(section.sectionId)
            });
        }
        
        return {
            title: reportTitle || "Medical Report",
            author: reportAuthor || "System Generated",
            date: new Date().toLocaleDateString(),
            sections: sections
        };
    }

    function getSectionContent(sectionId) {
        // This would be implemented to extract actual content from each section
        return "Section content for " + sectionId;
    }

    ColumnLayout {
        id: addGraphSection

        anchors.fill: parent
        anchors.margins: Style.defaultMargin

        // Enhanced Header with Report Controls and PDF Export
        Rectangle {
            Layout.fillWidth: true
            Layout.preferredHeight: headerLayout.implicitHeight + Style.defaultPadding * 2
            color: Style.panel.backgroundColor
            border.color: Style.panel.borderColor
            border.width: 1
            radius: Style.borderRadius

            ColumnLayout {
                id: headerLayout
                anchors.fill: parent
                anchors.margins: Style.defaultPadding
                spacing: Style.smallMargin

                // Report Title and Controls Row
                RowLayout {
                    Layout.fillWidth: true
                    spacing: Style.defaultPadding

                    TText {
                        text: "Medical Report"
                        font.bold: true
                        font.pixelSize: Style.fontSizeHeader
                        color: Style.textColor
                    }

                    Item { Layout.fillWidth: true }

                    CButton {
                        id: pdfExportButton
                        text: translate.tr("k_export_pdf") || "Export PDF"
                        enabled: listModel.count > 0 && !isExporting
                        onClicked: pdfExportDialog.open()
                        
                        Rectangle {
                            visible: isExporting
                            anchors.fill: parent
                            color: "transparent"
                            
                            BusyIndicator {
                                anchors.centerIn: parent
                                width: parent.height * 0.7
                                height: width
                                running: isExporting
                            }
                        }
                    }

                    CButton {
                        id: addSectionButton
                        objectName: "addSectionButton"
                        text: translate.tr("k_add_section")
                        onClicked: {
                            report.createSection();
                        }
                    }
                }

                // Report Metadata Row
                RowLayout {
                    Layout.fillWidth: true
                    spacing: Style.defaultPadding

                    TText {
                        text: "Title:"
                        font.bold: true
                        color: Style.textColor
                    }

                    CTextField {
                        id: reportTitleField
                        Layout.preferredWidth: 200
                        placeholderText: "Report Title"
                        text: report.reportTitle
                        onTextChanged: report.reportTitle = text
                    }

                    TText {
                        text: "Author:"
                        font.bold: true
                        color: Style.textColor
                    }

                    CTextField {
                        id: reportAuthorField
                        Layout.preferredWidth: 150
                        placeholderText: "Author Name"
                        text: report.reportAuthor
                        onTextChanged: report.reportAuthor = text
                    }

                    Item { Layout.fillWidth: true }

                    TText {
                        text: "Sections: " + listModel.count
                        color: Style.textColorDisabled
                    }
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
            
            // Enhanced scrolling behavior
            interactive: contentHeight > height
            flickableDirection: Flickable.VerticalFlick
            boundsBehavior: Flickable.StopAtBounds
            flickDeceleration: 3000
            maximumFlickVelocity: 1500
            
            // Smooth scrolling animation
            Behavior on contentY {
                NumberAnimation {
                    duration: 200
                    easing.type: Easing.OutQuad
                }
            }
            
            delegate: EnhancedSection {
                required property var modelData
                required property var model
                
                width: sectionsListView.width || 400
                height: 220  // Slightly increased default height
                
                sectionId: modelData.sectionId
                sectionName: modelData.sectionName || ""
                sectionType: modelData.sectionType || "graph"
                
                onDeleteRequested: function(id) {
                    report.deleteSection(id);
                }
            }
        }
    }


    // Enhanced Section Component with better controls and responsive design
    component EnhancedSection: Rectangle {
        id: reportSection
        
        property var sectionId: undefined
        property string sectionName: ""
        property string sectionType: "graph"
        
        signal deleteRequested(var id)
        
        height: 220
        color: Style.backgroundColor
        border.color: Style.borderColor
        border.width: 1
        radius: Style.borderRadius
        
        // Hover effect
        Behavior on border.color {
            ColorAnimation { duration: 150 }
        }
        
        MouseArea {
            id: sectionHoverArea
            anchors.fill: parent
            hoverEnabled: true
            propagateComposedEvents: true
            onEntered: reportSection.border.color = Style.highlightColor
            onExited: reportSection.border.color = Style.borderColor
        }
        
        // Enhanced resize handle with better visual feedback
        Rectangle {
            id: bottomResizeHandle
            width: parent.width
            height: 10
            anchors.bottom: parent.bottom
            color: "transparent"
            z: 10
            
            Rectangle {
                width: 60
                height: 4
                anchors.centerIn: parent
                color: bottomResizeArea.containsMouse ? Style.accentColor : Style.borderColor
                opacity: bottomResizeArea.containsMouse ? 1.0 : 0.6
                radius: 2
                
                Behavior on color { ColorAnimation { duration: 150 } }
                Behavior on opacity { NumberAnimation { duration: 150 } }
            }
            
            MouseArea {
                id: bottomResizeArea
                anchors.fill: parent
                hoverEnabled: true
                cursorShape: Qt.SizeVerCursor
                preventStealing: true
                propagateComposedEvents: false
                
                property real startY: 0
                property real startHeight: 0
                property bool resizing: false
                
                onPressed: function(mouse) {
                    mouse.accepted = true;
                    resizing = true;
                    startY = mouse.y;
                    startHeight = reportSection.height;
                    sectionsListView.interactive = false;
                }
                
                onPositionChanged: function(mouse) {
                    if (pressed && resizing) {
                        mouse.accepted = true;
                        var newHeight = startHeight + (mouse.y - startY);
                        if (newHeight >= 180 && newHeight <= 600) {
                            reportSection.height = newHeight;
                        }
                    }
                }
                
                onReleased: function(mouse) {
                    mouse.accepted = true;
                    resizing = false;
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
            anchors.bottomMargin: Style.defaultMargin + 10
            spacing: Style.smallPadding

            // Enhanced Section Controls with better layout
            Rectangle {
                Layout.fillWidth: true
                Layout.preferredHeight: controlsLayout.implicitHeight + Style.smallPadding * 2
                color: Style.panel.backgroundColor
                border.color: Style.panel.borderColor
                border.width: 1
                radius: Style.borderRadius / 2

                RowLayout {
                    id: controlsLayout
                    anchors.fill: parent
                    anchors.margins: Style.smallPadding
                    spacing: Style.smallMargin

                    // Section name with enhanced styling
                    Rectangle {
                        Layout.preferredWidth: 200
                        Layout.preferredHeight: Style.inputFieldHeight
                        color: Style.fieldBackgroundColor
                        border.color: sectionNameField.activeFocus ? Style.accentColor : Style.borderColor
                        border.width: 1
                        radius: Style.borderRadius / 2
                        
                        CTextField {
                            id: sectionNameField
                            anchors.fill: parent
                            anchors.margins: 2
                            placeholderText: "Section Name"
                            text: reportSection.sectionName
                            background: Rectangle { color: "transparent" }
                            
                            onTextChanged: {
                                reportSection.sectionName = text;
                                for (let i = 0; i < listModel.count; i++) {
                                    let item = listModel.get(i);
                                    if (item.sectionId === reportSection.sectionId) {
                                        listModel.setProperty(i, "sectionName", text);
                                        break;
                                    }
                                }
                            }
                        }
                    }

                    // Enhanced type toggle with visual indicators
                    Rectangle {
                        Layout.preferredWidth: 140
                        Layout.preferredHeight: Style.inputFieldHeight
                        color: toggleSectionTypeButton.pressed ? Style.accentColor : Style.button.backgroundColor
                        border.color: Style.button.borderColor
                        border.width: 1
                        radius: Style.borderRadius / 2
                        
                        Behavior on color { ColorAnimation { duration: 150 } }
                        
                        CButton {
                            id: toggleSectionTypeButton
                            anchors.fill: parent
                            anchors.margins: 1
                            text: getSectionTypeButtonText()
                            background: Rectangle { color: "transparent" }
                            onClicked: cycleSectionType()
                        }
                    }

                    // Navigation buttons for seamless switching
                    Rectangle {
                        Layout.preferredWidth: navigationRow.implicitWidth + Style.smallPadding * 2
                        Layout.preferredHeight: Style.inputFieldHeight
                        color: Style.panel.backgroundColor
                        border.color: Style.panel.borderColor
                        border.width: 1
                        radius: Style.borderRadius / 2

                        RowLayout {
                            id: navigationRow
                            anchors.centerIn: parent
                            spacing: 2

                            Rectangle {
                                width: 8
                                height: 8
                                radius: 4
                                color: reportSection.sectionType === "graph" ? Style.accentColor : Style.borderColor
                                
                                MouseArea {
                                    anchors.fill: parent
                                    onClicked: setSectionType("graph")
                                    cursorShape: Qt.PointingHandCursor
                                }
                            }

                            Rectangle {
                                width: 8
                                height: 8
                                radius: 4
                                color: reportSection.sectionType === "text" ? Style.accentColor : Style.borderColor
                                
                                MouseArea {
                                    anchors.fill: parent
                                    onClicked: setSectionType("text")
                                    cursorShape: Qt.PointingHandCursor
                                }
                            }

                            Rectangle {
                                width: 8
                                height: 8
                                radius: 4
                                color: reportSection.sectionType === "score" ? Style.accentColor : Style.borderColor
                                
                                MouseArea {
                                    anchors.fill: parent
                                    onClicked: setSectionType("score")
                                    cursorShape: Qt.PointingHandCursor
                                }
                            }
                        }
                    }

                    Item { Layout.fillWidth: true }

                    // Enhanced delete button
                    Rectangle {
                        width: Style.smallButtonHeight
                        height: Style.smallButtonHeight
                        color: deleteSectionButton.pressed ? Style.textColorError : "transparent"
                        border.color: deleteSectionButton.hovered ? Style.textColorError : Style.borderColor
                        border.width: 1
                        radius: Style.borderRadius / 2
                        
                        Behavior on color { ColorAnimation { duration: 150 } }
                        Behavior on border.color { ColorAnimation { duration: 150 } }
                        
                        CButton {
                            id: deleteSectionButton
                            anchors.fill: parent
                            text: "×"
                            font.pixelSize: 16
                            font.bold: true
                            background: Rectangle { color: "transparent" }
                            onClicked: reportSection.deleteRequested(reportSection.sectionId)
                        }
                    }
                }
            }

            // Enhanced content loader with smooth transitions
            Loader {
                id: contentLoader
                Layout.fillWidth: true
                Layout.fillHeight: true
                
                Behavior on opacity {
                    NumberAnimation { duration: 200 }
                }
                
                Component.onCompleted: updateContent()
                
                function updateContent() {
                    opacity = 0;
                    
                    if (reportSection.sectionType === "score") {
                        source = "ScoreReportSection.qml"
                    } else {
                        sourceComponent = enhancedSwitchComponent
                    }
                    
                    opacityTimer.start();
                }
                
                Timer {
                    id: opacityTimer
                    interval: 100
                    onTriggered: contentLoader.opacity = 1
                }
            }
        }
        
        function getSectionTypeButtonText() {
            switch (reportSection.sectionType) {
                case "graph": return "📊 Graph"
                case "text": return "📝 Text"
                case "score": return "🎯 Score"
                default: return "Switch Type"
            }
        }
        
        function setSectionType(newType) {
            if (reportSection.sectionType !== newType) {
                reportSection.sectionType = newType;
                updateModel();
                contentLoader.updateContent();
            }
        }
        
        function cycleSectionType() {
            switch (reportSection.sectionType) {
                case "graph":
                    setSectionType("text");
                    break;
                case "text":
                    setSectionType("score");
                    break;
                case "score":
                    setSectionType("graph");
                    break;
                default:
                    setSectionType("graph");
            }
        }
        
        function updateModel() {
            for (let i = 0; i < listModel.count; i++) {
                let item = listModel.get(i);
                if (item.sectionId === reportSection.sectionId) {
                    listModel.setProperty(i, "sectionType", reportSection.sectionType);
                    break;
                }
            }
        }
        
        // Enhanced Switch Component with improved text editing and responsive design
        Component {
            id: enhancedSwitchComponent
            
            Rectangle {
                id: switchContainer
                color: "transparent"
                
                property bool showingGraph: reportSection.sectionType === "graph"
                
                // Smooth transition between graph and text modes
                Behavior on opacity {
                    NumberAnimation { duration: 200 }
                }
                
                Loader {
                    id: contentSwitchLoader
                    anchors.fill: parent
                    
                    sourceComponent: switchContainer.showingGraph ? 
                        enhancedGraphSelector : enhancedTextEditor
                        
                    Behavior on opacity {
                        NumberAnimation { duration: 150 }
                    }
                }
                
                onShowingGraphChanged: {
                    contentSwitchLoader.opacity = 0;
                    contentSwitchTimer.start();
                }
                
                Timer {
                    id: contentSwitchTimer
                    interval: 150
                    onTriggered: contentSwitchLoader.opacity = 1
                }
            }
        }
        
        // Enhanced Graph Selector with better responsive design
        Component {
            id: enhancedGraphSelector
            
            ContentRect {
                id: graphSelector
                property var graphList: ["Bar", "Radar", "Gauge", "TrafficLight"]
                property var selectedParameters: []
                fillParentWidth: false

                ColumnLayout {
                    anchors.fill: parent
                    spacing: Style.defaultPadding

                    // Enhanced graph type selection with visual indicators
                    Rectangle {
                        Layout.fillWidth: true
                        Layout.preferredHeight: graphControlsLayout.implicitHeight + Style.smallPadding * 2
                        color: Style.panel.backgroundColor
                        border.color: Style.panel.borderColor
                        border.width: 1
                        radius: Style.borderRadius / 2

                        RowLayout {
                            id: graphControlsLayout
                            anchors.fill: parent
                            anchors.margins: Style.smallPadding
                            spacing: Style.defaultPadding

                            // Graph type selector with enhanced styling
                            Rectangle {
                                Layout.preferredWidth: 200
                                Layout.preferredHeight: Style.inputFieldHeight
                                color: Style.fieldBackgroundColor
                                border.color: graphTypeSelector.activeFocus ? Style.accentColor : Style.borderColor
                                border.width: 1
                                radius: Style.borderRadius / 2

                                CComboBox {
                                    id: graphTypeSelector
                                    anchors.fill: parent
                                    anchors.margins: 2
                                    model: graphSelector.graphList
                                    currentIndex: 0
                                    background: Rectangle { color: "transparent" }
                                    onCurrentIndexChanged: {
                                        console.log("Selected graph type:", graphTypeSelector.currentText);
                                    }
                                }
                            }

                            // Enhanced parameter selection button
                            Rectangle {
                                Layout.preferredWidth: 150
                                Layout.preferredHeight: Style.inputFieldHeight
                                color: selectParametersButton.pressed ? Style.accentColor : Style.button.backgroundColor
                                border.color: Style.button.borderColor
                                border.width: 1
                                radius: Style.borderRadius / 2

                                CButton {
                                    id: selectParametersButton
                                    anchors.fill: parent
                                    anchors.margins: 1
                                    text: translate.tr("k_select_parameters")
                                    background: Rectangle { color: "transparent" }
                                    onClicked: selectParametersPopup.open()
                                }
                            }

                            Item { Layout.fillWidth: true }

                            // Parameter count indicator
                            Rectangle {
                                Layout.preferredWidth: paramCountText.implicitWidth + Style.smallPadding * 2
                                Layout.preferredHeight: Style.inputFieldHeight
                                color: selectedParameters.length > 0 ? Style.accentColor : Style.borderColor
                                radius: Style.borderRadius
                                opacity: 0.8

                                Text {
                                    id: paramCountText
                                    anchors.centerIn: parent
                                    text: selectedParameters.length + " params"
                                    color: "white"
                                    font.pixelSize: Style.fontSizeSmall
                                    font.bold: true
                                }
                            }
                        }
                    }

                    // Enhanced parameter tags with responsive flow layout
                    ScrollView {
                        Layout.fillWidth: true
                        Layout.preferredHeight: Math.min(80, selectedParameters.length > 0 ? 
                            Math.ceil(selectedParameters.length / Math.floor(width / 120)) * 30 : 0)
                        visible: selectedParameters.length > 0
                        clip: true

                        Flow {
                            width: parent.width
                            spacing: Style.smallMargin
                            
                            Repeater {
                                model: selectedParameters

                                Rectangle {
                                    width: Math.min(paramText.implicitWidth + 20, 150)
                                    height: 26
                                    color: Style.accentColor
                                    radius: 13
                                    border.color: Style.borderColor
                                    border.width: 1
                                    
                                    // Hover effect
                                    MouseArea {
                                        id: paramHoverArea
                                        anchors.fill: parent
                                        hoverEnabled: true
                                        onEntered: parent.color = Qt.darker(Style.accentColor, 1.1)
                                        onExited: parent.color = Style.accentColor
                                        onClicked: {
                                            var index = selectedParameters.indexOf(modelData);
                                            if (index !== -1) {
                                                selectedParameters.splice(index, 1);
                                                selectedParametersChanged();
                                            }
                                        }
                                        cursorShape: Qt.PointingHandCursor
                                    }
                                    
                                    Text {
                                        id: paramText
                                        anchors.centerIn: parent
                                        text: modelData
                                        font.pixelSize: Style.fontSizeSmall
                                        color: "white"
                                        elide: Text.ElideRight
                                        maximumLineCount: 1
                                    }
                                }
                            }
                        }
                    }
                    
                    // Enhanced graph display with responsive scaling
                    Rectangle {
                        Layout.fillWidth: true
                        Layout.fillHeight: true
                        Layout.minimumHeight: 200
                        color: "transparent"
                        border.color: selectedParameters.length > 0 ? Style.borderColor : "transparent"
                        border.width: selectedParameters.length > 0 ? 1 : 0
                        radius: Style.borderRadius
                        visible: selectedParameters.length > 0

                        Loader {
                            id: graphLoader
                            anchors.fill: parent
                            anchors.margins: selectedParameters.length > 0 ? 8 : 0
                            
                            property var graphParameters: selectedParameters
                            
                            sourceComponent: {
                                if (selectedParameters.length === 0) return null;
                                
                                switch(graphTypeSelector.currentText) {
                                    case "Bar": return responsiveBarGraph;
                                    case "Radar": return responsiveRadarCanvas;
                                    case "Gauge": return responsiveGaugeCanvas;
                                    case "TrafficLight": return responsiveTrafficLightCanvas;
                                    default: return null;
                                }
                            }
                        }
                    }
                }

                // Enhanced parameter selection popup
                Popup {
                    id: selectParametersPopup
                    modal: true
                    closePolicy: Popup.CloseOnPressOutside | Popup.CloseOnEscape
                    width: 420
                    height: 450
                    x: (parent.width - width) / 2
                    y: (parent.height - height) / 2

                    background: Rectangle {
                        color: Style.backgroundColor
                        border.color: Style.panel.borderColor
                        border.width: 2
                        radius: Style.borderRadius
                    }

                    contentItem: ColumnLayout {
                        spacing: Style.defaultPadding

                        Rectangle {
                            Layout.fillWidth: true
                            Layout.preferredHeight: 50
                            color: Style.panel.backgroundColor
                            radius: Style.borderRadius / 2

                            Text {
                                anchors.centerIn: parent
                                text: translate.tr("k_select_parameters_for_graph")
                                font.bold: true
                                font.pixelSize: Style.fontSizeMedium
                                color: Style.textColor
                            }
                        }

                        ScrollView {
                            Layout.fillWidth: true
                            Layout.fillHeight: true
                            clip: true
                            
                            ListView {
                                id: parametersListView
                                model: mainBridge ? mainBridge.get_patient_keys() : []
                                spacing: 2
                                
                                delegate: Rectangle {
                                    required property var modelData
                                    width: parametersListView.width
                                    height: 35
                                    color: checkBox.checked ? Style.highlightColor : 
                                           (checkBoxArea.containsMouse ? Style.panel.backgroundColor : "transparent")
                                    radius: Style.borderRadius / 2

                                    MouseArea {
                                        id: checkBoxArea
                                        anchors.fill: parent
                                        hoverEnabled: true
                                        onClicked: checkBox.toggle()
                                    }

                                    CheckBox {
                                        id: checkBox
                                        anchors.verticalCenter: parent.verticalCenter
                                        anchors.left: parent.left
                                        anchors.leftMargin: Style.defaultPadding
                                        text: modelData
                                        checked: selectedParameters.indexOf(modelData) !== -1
                                        font.pixelSize: Style.fontSizeDefault
                                        
                                        onCheckedChanged: {
                                            if (checked) {
                                                if (selectedParameters.indexOf(modelData) === -1) {
                                                    selectedParameters.push(modelData);
                                                    selectedParametersChanged();
                                                }
                                            } else {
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

                        Rectangle {
                            Layout.fillWidth: true
                            Layout.preferredHeight: 40
                            color: Style.panel.backgroundColor
                            radius: Style.borderRadius / 2

                            RowLayout {
                                anchors.fill: parent
                                anchors.margins: Style.smallPadding

                                Text {
                                    text: "Selected: " + selectedParameters.length
                                    color: Style.textColor
                                    font.pixelSize: Style.fontSizeSmall
                                }

                                Item { Layout.fillWidth: true }

                                CButton {
                                    text: translate.tr("k_close")
                                    onClicked: selectParametersPopup.close()
                                }
                            }
                        }
                    }
                }
            }
        }
        
        // Enhanced Text Editor with Markdown Support
        Component {
            id: enhancedTextEditor
            
            Rectangle {
                id: textEditorContainer
                color: "transparent"
                
                property bool previewMode: false
                property string textContent: ""

                ColumnLayout {
                    anchors.fill: parent
                    spacing: Style.smallPadding

                    // Text editing toolbar with comprehensive formatting controls
                    Rectangle {
                        Layout.fillWidth: true
                        Layout.preferredHeight: Math.max(36, toolbarLayout.implicitHeight + Style.smallPadding * 2)
                        color: Style.panel.backgroundColor
                        border.color: Style.panel.borderColor
                        border.width: 1
                        radius: Style.borderRadius / 2

                        // Make toolbar scrollable if content exceeds width
                        ScrollView {
                            anchors.fill: parent
                            anchors.margins: Style.smallPadding
                            contentWidth: toolbarLayout.implicitWidth
                            ScrollBar.horizontal.policy: ScrollBar.AsNeeded
                            ScrollBar.vertical.policy: ScrollBar.AlwaysOff
                            clip: true

                            RowLayout {
                                id: toolbarLayout
                                height: parent.height
                                spacing: 4  // Reduced spacing for better fit

                                // Bold, Italic, Underline format buttons - Explicit implementation
                                Rectangle {
                                    width: 26
                                    height: 26
                                    color: {
                                        if (boldButton.pressed) return Style.accentColor;
                                        if (textEditor && isFormatActive("bold")) return Qt.lighter(Style.accentColor, 1.3);
                                        if (boldButton.hovered) return Style.highlightColor;
                                        return Style.button.backgroundColor;
                                    }
                                    radius: Style.borderRadius / 2
                                    border.color: (textEditor && isFormatActive("bold")) ? Style.accentColor : Style.borderColor
                                    border.width: 1

                                    Behavior on color { ColorAnimation { duration: 150 } }
                                    Behavior on border.color { ColorAnimation { duration: 150 } }

                                    Text {
                                        anchors.centerIn: parent
                                        text: "B"
                                        font.bold: true
                                        font.pixelSize: Style.fontSizeSmall
                                        color: Style.textColor
                                    }

                                    MouseArea {
                                        id: boldButton
                                        anchors.fill: parent
                                        hoverEnabled: true
                                        onClicked: toggleFormat("**", "bold")
                                        cursorShape: Qt.PointingHandCursor
                                    }

                                    ToolTip {
                                        visible: boldButton.containsMouse
                                        text: "Bold (**text**)"
                                        delay: 500
                                    }
                                }

                                Rectangle {
                                    width: 26
                                    height: 26
                                    color: {
                                        if (italicButton.pressed) return Style.accentColor;
                                        if (textEditor && isFormatActive("italic")) return Qt.lighter(Style.accentColor, 1.3);
                                        if (italicButton.hovered) return Style.highlightColor;
                                        return Style.button.backgroundColor;
                                    }
                                    radius: Style.borderRadius / 2
                                    border.color: (textEditor && isFormatActive("italic")) ? Style.accentColor : Style.borderColor
                                    border.width: 1

                                    Behavior on color { ColorAnimation { duration: 150 } }
                                    Behavior on border.color { ColorAnimation { duration: 150 } }

                                    Text {
                                        anchors.centerIn: parent
                                        text: "I"
                                        font.italic: true
                                        font.pixelSize: Style.fontSizeSmall
                                        color: Style.textColor
                                    }

                                    MouseArea {
                                        id: italicButton
                                        anchors.fill: parent
                                        hoverEnabled: true
                                        onClicked: toggleFormat("*", "italic")
                                        cursorShape: Qt.PointingHandCursor
                                    }

                                    ToolTip {
                                        visible: italicButton.containsMouse
                                        text: "Italic (*text*)"
                                        delay: 500
                                    }
                                }

                                Rectangle {
                                    width: 26
                                    height: 26
                                    color: {
                                        if (underlineButton.pressed) return Style.accentColor;
                                        if (textEditor && isFormatActive("underline")) return Qt.lighter(Style.accentColor, 1.3);
                                        if (underlineButton.hovered) return Style.highlightColor;
                                        return Style.button.backgroundColor;
                                    }
                                    radius: Style.borderRadius / 2
                                    border.color: (textEditor && isFormatActive("underline")) ? Style.accentColor : Style.borderColor
                                    border.width: 1

                                    Behavior on color { ColorAnimation { duration: 150 } }
                                    Behavior on border.color { ColorAnimation { duration: 150 } }

                                    Text {
                                        anchors.centerIn: parent
                                        text: "U"
                                        font.underline: true
                                        font.pixelSize: Style.fontSizeSmall
                                        color: Style.textColor
                                    }

                                    MouseArea {
                                        id: underlineButton
                                        anchors.fill: parent
                                        hoverEnabled: true
                                        onClicked: toggleFormat("_", "underline")
                                        cursorShape: Qt.PointingHandCursor
                                    }

                                    ToolTip {
                                        visible: underlineButton.containsMouse
                                        text: "Underline (_text_)"
                                        delay: 500
                                    }
                                }

                                Rectangle {
                                    width: 1
                                    height: 22
                                    color: Style.borderColor
                                    opacity: 0.6
                                }

                                // Header format buttons
                                Repeater {
                                    model: [
                                        {text: "H1", format: "# ", tooltip: "Header 1 (# text)", width: 28},
                                        {text: "H2", format: "## ", tooltip: "Header 2 (## text)", width: 28}
                                    ]

                                    Rectangle {
                                        width: modelData.width
                                        height: 24
                                        color: headerButton.pressed ? Style.accentColor : 
                                               (headerButton.hovered ? Style.highlightColor : "transparent")
                                        radius: Style.borderRadius / 2
                                        border.color: Style.borderColor
                                        border.width: headerButton.hovered ? 1 : 0

                                        Text {
                                            anchors.centerIn: parent
                                            text: modelData.text
                                            font.bold: true
                                            font.pixelSize: Style.fontSizeSmall - 1
                                            color: Style.textColor
                                        }

                                        MouseArea {
                                            id: headerButton
                                            anchors.fill: parent
                                            hoverEnabled: true
                                            onClicked: insertFormat(modelData.format)
                                            cursorShape: Qt.PointingHandCursor
                                        }

                                        ToolTip {
                                            visible: headerButton.containsMouse
                                            text: modelData ? (modelData.tooltip || "Header") : "Header"
                                            delay: 500
                                        }
                                    }
                                }

                                Rectangle {
                                    width: 1
                                    height: 20
                                    color: Style.borderColor
                                    opacity: 0.5
                                }

                                // Font size adjustment controls
                                Rectangle {
                                    width: fontSizeLayout.implicitWidth + 6
                                    height: 24
                                    color: "transparent"
                                    border.color: Style.borderColor
                                    border.width: 1
                                    radius: Style.borderRadius / 2

                                    RowLayout {
                                        id: fontSizeLayout
                                        anchors.centerIn: parent
                                        spacing: 1

                                        Rectangle {
                                            width: 18
                                            height: 20
                                            color: decreaseSizeButton.pressed ? Style.accentColor : 
                                                   (decreaseSizeButton.hovered ? Style.highlightColor : "transparent")
                                            radius: 2

                                            Text {
                                                anchors.centerIn: parent
                                                text: "A⁻"
                                                font.pixelSize: Style.fontSizeSmall - 2
                                                font.bold: true
                                                color: Style.textColor
                                            }

                                            MouseArea {
                                                id: decreaseSizeButton
                                                anchors.fill: parent
                                                hoverEnabled: true
                                                onClicked: adjustFontSize(-1)
                                                cursorShape: Qt.PointingHandCursor
                                            }

                                            ToolTip {
                                                visible: decreaseSizeButton.containsMouse
                                                text: "Decrease font size"
                                                delay: 500
                                            }
                                        }

                                        Text {
                                            text: Math.round(textEditor.font.pixelSize)
                                            font.pixelSize: Style.fontSizeSmall - 1
                                            color: Style.textColorDisabled
                                            horizontalAlignment: Text.AlignHCenter
                                            Layout.preferredWidth: 18
                                        }

                                        Rectangle {
                                            width: 18
                                            height: 20
                                            color: increaseSizeButton.pressed ? Style.accentColor : 
                                                   (increaseSizeButton.hovered ? Style.highlightColor : "transparent")
                                            radius: 2

                                            Text {
                                                anchors.centerIn: parent
                                                text: "A⁺"
                                                font.pixelSize: Style.fontSizeSmall - 2
                                                font.bold: true
                                                color: Style.textColor
                                            }

                                            MouseArea {
                                                id: increaseSizeButton
                                                anchors.fill: parent
                                                hoverEnabled: true
                                                onClicked: adjustFontSize(1)
                                                cursorShape: Qt.PointingHandCursor
                                            }

                                            ToolTip {
                                                visible: increaseSizeButton.containsMouse
                                                text: "Increase font size"
                                                delay: 500
                                            }
                                        }
                                    }
                                }

                                Rectangle {
                                    width: 1
                                    height: 20
                                    color: Style.borderColor
                                    opacity: 0.5
                                }

                                // Bullet point and list controls
                                Repeater {
                                    model: [
                                        {text: "•", format: "- ", tooltip: "Bullet Point (- text)", icon: "•", width: 24},
                                        {text: "1.", format: "1. ", tooltip: "Numbered List (1. text)", icon: "1.", width: 26},
                                        {text: "☐", format: "- [ ] ", tooltip: "Checkbox (- [ ] text)", icon: "☐", width: 24}
                                    ]

                                    Rectangle {
                                        width: modelData.width
                                        height: 24
                                        color: listButton.pressed ? Style.accentColor : 
                                               (listButton.hovered ? Style.highlightColor : "transparent")
                                        radius: Style.borderRadius / 2
                                        border.color: Style.borderColor
                                        border.width: listButton.hovered ? 1 : 0

                                        Text {
                                            anchors.centerIn: parent
                                            text: modelData.icon
                                            font.pixelSize: Style.fontSizeSmall - 1
                                            color: Style.textColor
                                        }

                                        MouseArea {
                                            id: listButton
                                            anchors.fill: parent
                                            hoverEnabled: true
                                            onClicked: insertListItem(modelData.format)
                                            cursorShape: Qt.PointingHandCursor
                                        }

                                        ToolTip {
                                            visible: listButton.containsMouse
                                            text: modelData ? (modelData.tooltip || "List") : "List"
                                            delay: 500
                                        }
                                    }
                                }

                                Rectangle {
                                    width: 1
                                    height: 20
                                    color: Style.borderColor
                                    opacity: 0.5
                                }

                                // Preview/Edit toggle
                                Rectangle {
                                    width: 50
                                    height: 24
                                    color: previewButton.pressed ? Style.accentColor : 
                                           (previewButton.hovered ? Style.highlightColor : "transparent")
                                    radius: Style.borderRadius / 2
                                    border.color: Style.borderColor
                                    border.width: previewButton.hovered ? 1 : 0

                                    Text {
                                        anchors.centerIn: parent
                                        text: textEditorContainer.previewMode ? "Edit" : "Preview"
                                        font.pixelSize: Style.fontSizeSmall - 1
                                        color: Style.textColor
                                    }

                                    MouseArea {
                                        id: previewButton
                                        anchors.fill: parent
                                        hoverEnabled: true
                                        onClicked: textEditorContainer.previewMode = !textEditorContainer.previewMode
                                        cursorShape: Qt.PointingHandCursor
                                    }
                                }

                                // Spacer to push character count to the right
                                Item {
                                    Layout.fillWidth: true
                                    Layout.minimumWidth: 10
                                }

                                // Character count
                                Text {
                                    text: textEditor.length + " chars"
                                    font.pixelSize: Style.fontSizeSmall - 1
                                    color: Style.textColorDisabled
                                }
                            }
                        }
                    }

                    // Text content area with enhanced styling
                    Rectangle {
                        Layout.fillWidth: true
                        Layout.fillHeight: true
                        color: Style.fieldBackgroundColor
                        border.color: textEditor.activeFocus ? Style.accentColor : Style.borderColor
                        border.width: 1
                        radius: Style.borderRadius

                        Behavior on border.color {
                            ColorAnimation { duration: 150 }
                        }

                        // Edit mode
                        ScrollView {
                            id: editScrollView
                            anchors.fill: parent
                            anchors.margins: Style.smallPadding
                            visible: !textEditorContainer.previewMode
                            clip: true

                            TextArea {
                                id: textEditor
                                placeholderText: "Enter your text content here...\n\nMarkdown formatting supported:\n**bold**, *italic*, _underline_, # Header, - List items"
                                wrapMode: TextArea.Wrap
                                selectByMouse: true
                                font.family: "Consolas, Monaco, monospace"
                                font.pixelSize: Style.fontSizeDefault
                                color: Style.textColor
                                selectionColor: Style.highlightColor
                                
                                // Enhanced responsive font sizing with adjustment capability
                                property real baseFontSize: Style.fontSizeDefault
                                property real currentFontSize: Style.fontSizeDefault
                                property var activeFormats: ({})  // Track active formatting states
                                
                                Component.onCompleted: {
                                    updateFontSize();
                                    currentFontSize = font.pixelSize;
                                }
                                
                                function updateFontSize() {
                                    var containerWidth = textEditorContainer.width;
                                    var scaleFactor = 1.0;
                                    
                                    if (containerWidth < 300) {
                                        scaleFactor = 0.85;
                                    } else if (containerWidth < 500) {
                                        scaleFactor = 0.9;
                                    } else if (containerWidth > 800) {
                                        scaleFactor = 1.1;
                                    }
                                    
                                    font.pixelSize = currentFontSize * scaleFactor;
                                }

                                onTextChanged: {
                                    textEditorContainer.textContent = text;
                                    updateActiveFormats();
                                }

                                onCursorPositionChanged: updateActiveFormats()
                                onSelectionStartChanged: updateActiveFormats()
                                onSelectionEndChanged: updateActiveFormats()

                                function updateActiveFormats() {
                                    var cursor = cursorPosition;
                                    var selStart = selectionStart;
                                    var selEnd = selectionEnd;
                                    var checkPos = selStart !== selEnd ? selStart : cursor;
                                    
                                    // Check if cursor is within formatted text
                                    var textBefore = text.substring(Math.max(0, checkPos - 10), checkPos);
                                    var textAfter = text.substring(checkPos, Math.min(text.length, checkPos + 10));
                                    
                                    activeFormats = {
                                        bold: isWithinFormat(textBefore, textAfter, "**"),
                                        italic: isWithinFormat(textBefore, textAfter, "*", "**"), // Exclude bold
                                        underline: isWithinFormat(textBefore, textAfter, "_")
                                    };
                                }

                                function isWithinFormat(before, after, marker, exclude = null) {
                                    // Remove excluded markers first
                                    if (exclude) {
                                        before = before.replace(new RegExp(exclude.replace(/[.*+?^${}()|[\]\\]/g, '\\$&'), 'g'), '');
                                        after = after.replace(new RegExp(exclude.replace(/[.*+?^${}()|[\]\\]/g, '\\$&'), 'g'), '');
                                    }
                                    
                                    var beforeCount = (before.match(new RegExp(marker.replace(/[.*+?^${}()|[\]\\]/g, '\\$&'), 'g')) || []).length;
                                    var afterCount = (after.match(new RegExp(marker.replace(/[.*+?^${}()|[\]\\]/g, '\\$&'), 'g')) || []).length;
                                    
                                    return (beforeCount % 2 === 1) && (afterCount % 2 === 1);
                                }

                                background: Rectangle {
                                    color: "transparent"
                                }

                                // Line numbers (optional)
                                Rectangle {
                                    id: lineNumbers
                                    width: 40
                                    anchors.left: parent.left
                                    anchors.top: parent.top
                                    anchors.bottom: parent.bottom
                                    color: Style.panel.backgroundColor
                                    opacity: 0.5
                                    visible: textEditor.length > 200

                                    Column {
                                        anchors.top: parent.top
                                        anchors.left: parent.left
                                        anchors.margins: 4
                                        
                                        Repeater {
                                            model: Math.max(1, textEditor.lineCount)
                                            delegate: Text {
                                                required property int index
                                                text: index + 1
                                                font.pixelSize: Style.fontSizeSmall
                                                color: Style.textColorDisabled
                                                width: 30
                                            }
                                        }
                                    }
                                }
                            }
                        }

                        // Preview mode with markdown rendering
                        ScrollView {
                            id: previewScrollView
                            anchors.fill: parent
                            anchors.margins: Style.defaultPadding
                            visible: textEditorContainer.previewMode
                            clip: true

                            Text {
                                id: previewText
                                width: previewScrollView.width
                                text: renderMarkdown(textEditorContainer.textContent)
                                wrapMode: Text.WordWrap
                                textFormat: Text.RichText
                                font.pixelSize: Style.fontSizeDefault
                                color: Style.textColor
                                lineHeight: 1.4
                            }
                        }
                    }
                }

                // Responsive font size adjustment
                onWidthChanged: {
                    if (textEditor) {
                        textEditor.updateFontSize();
                    }
                }

                function insertFormat(formatString) {
                    var cursorPos = textEditor.cursorPosition;
                    var selectedText = textEditor.selectedText;
                    
                    if (selectedText.length > 0) {
                        // Wrap selected text
                        var newText = textEditor.text.substring(0, textEditor.selectionStart) +
                                     formatString + selectedText + formatString +
                                     textEditor.text.substring(textEditor.selectionEnd);
                        textEditor.text = newText;
                        textEditor.cursorPosition = cursorPos + formatString.length * 2 + selectedText.length;
                    } else {
                        // Insert at cursor
                        textEditor.insert(cursorPos, formatString);
                        textEditor.cursorPosition = cursorPos + formatString.length;
                    }
                    textEditor.forceActiveFocus();
                }

                // Enhanced toggle format function for formatting buttons
                function toggleFormat(formatString, formatType) {
                    var cursorPos = textEditor.cursorPosition;
                    var selectedText = textEditor.selectedText;
                    var selStart = textEditor.selectionStart;
                    var selEnd = textEditor.selectionEnd;
                    
                    if (selectedText.length > 0) {
                        // Check if selected text is already formatted
                        var beforeSelection = textEditor.text.substring(Math.max(0, selStart - formatString.length), selStart);
                        var afterSelection = textEditor.text.substring(selEnd, Math.min(textEditor.text.length, selEnd + formatString.length));
                        
                        if (beforeSelection === formatString && afterSelection === formatString) {
                            // Remove formatting
                            var newText = textEditor.text.substring(0, selStart - formatString.length) +
                                         selectedText +
                                         textEditor.text.substring(selEnd + formatString.length);
                            textEditor.text = newText;
                            textEditor.select(selStart - formatString.length, selEnd - formatString.length);
                        } else {
                            // Add formatting
                            var newText = textEditor.text.substring(0, selStart) +
                                         formatString + selectedText + formatString +
                                         textEditor.text.substring(selEnd);
                            textEditor.text = newText;
                            textEditor.select(selStart + formatString.length, selEnd + formatString.length);
                        }
                    } else {
                        // No selection - check if cursor is within formatted text
                        if (textEditor.activeFormats[formatType]) {
                            // Find and remove the nearest formatting markers
                            removeNearestFormat(formatString);
                        } else {
                            // Insert formatting markers
                            textEditor.insert(cursorPos, formatString + formatString);
                            textEditor.cursorPosition = cursorPos + formatString.length;
                        }
                    }
                    textEditor.forceActiveFocus();
                }

                function removeNearestFormat(formatString) {
                    var cursor = textEditor.cursorPosition;
                    var text = textEditor.text;
                    
                    // Find the nearest formatting markers
                    var beforePos = text.lastIndexOf(formatString, cursor - 1);
                    var afterPos = text.indexOf(formatString, cursor);
                    
                    if (beforePos !== -1 && afterPos !== -1) {
                        // Remove the formatting markers
                        var newText = text.substring(0, beforePos) +
                                     text.substring(beforePos + formatString.length, afterPos) +
                                     text.substring(afterPos + formatString.length);
                        var newCursor = cursor - formatString.length;
                        textEditor.text = newText;
                        textEditor.cursorPosition = Math.max(0, newCursor);
                    }
                }

                function adjustFontSize(delta) {
                    var newSize = textEditor.currentFontSize + (delta * 2);
                    
                    // Clamp font size between reasonable limits
                    if (newSize >= 8 && newSize <= 32) {
                        textEditor.currentFontSize = newSize;
                        textEditor.updateFontSize();
                    }
                }

                function insertListItem(formatString) {
                    var cursorPos = textEditor.cursorPosition;
                    var text = textEditor.text;
                    
                    // Find the start of the current line
                    var lineStart = text.lastIndexOf('\n', cursorPos - 1) + 1;
                    
                    if (lineStart === cursorPos || text.substring(lineStart, cursorPos).trim() === '') {
                        // At beginning of line or empty line - insert list marker
                        textEditor.insert(lineStart, formatString);
                        textEditor.cursorPosition = lineStart + formatString.length;
                    } else {
                        // Insert new line with list marker
                        textEditor.insert(cursorPos, '\n' + formatString);
                        textEditor.cursorPosition = cursorPos + 1 + formatString.length;
                    }
                    textEditor.forceActiveFocus();
                }

                function isFormatActive(formatType) {
                    if (!textEditor || !textEditor.activeFormats) {
                        return false;
                    }
                    return textEditor.activeFormats[formatType] === true;
                }

                function renderMarkdown(text) {
                    if (!text) return "";
                    
                    // Enhanced markdown rendering with underline support
                    var html = text
                        .replace(/\*\*(.*?)\*\*/g, '<b>$1</b>')       // Bold
                        .replace(/(?<!\*)\*([^*]+)\*(?!\*)/g, '<i>$1</i>')  // Italic (not bold)
                        .replace(/_(.*?)_/g, '<u>$1</u>')            // Underline
                        .replace(/^# (.*$)/gm, '<h1 style="font-size: 18px; font-weight: bold; margin: 10px 0 5px 0;">$1</h1>')
                        .replace(/^## (.*$)/gm, '<h2 style="font-size: 16px; font-weight: bold; margin: 8px 0 4px 0;">$1</h2>')
                        .replace(/^### (.*$)/gm, '<h3 style="font-size: 14px; font-weight: bold; margin: 6px 0 3px 0;">$1</h3>')
                        .replace(/^- \[ \] (.*$)/gm, '<li style="list-style: none;"><span style="font-family: monospace;">☐ </span>$1</li>')  // Checkboxes
                        .replace(/^- \[x\] (.*$)/gm, '<li style="list-style: none;"><span style="font-family: monospace;">☑ </span>$1</li>')  // Checked boxes
                        .replace(/^- (.*$)/gm, '<li>$1</li>')         // Bullet points
                        .replace(/^\d+\. (.*$)/gm, '<li style="list-style-type: decimal;">$1</li>')  // Numbered lists
                        .replace(/\n/g, '<br>');
                    
                    // Wrap consecutive list items in appropriate containers
                    if (html.includes('<li>')) {
                        // Handle bullet lists
                        html = html.replace(/(<li>(?!.*style="list-style).*?<\/li>)(?:\s*<br>\s*<li>(?!.*style="list-style).*?<\/li>)*/g, 
                                          '<ul style="margin: 5px 0; padding-left: 20px;">$&</ul>');
                        
                        // Handle numbered lists
                        html = html.replace(/(<li style="list-style-type: decimal;">.*?<\/li>)(?:\s*<br>\s*<li style="list-style-type: decimal;">.*?<\/li>)*/g, 
                                          '<ol style="margin: 5px 0; padding-left: 20px;">$&</ol>');
                                          
                        // Handle checkbox lists
                        html = html.replace(/(<li style="list-style: none;">.*?<\/li>)(?:\s*<br>\s*<li style="list-style: none;">.*?<\/li>)*/g, 
                                          '<ul style="margin: 5px 0; padding-left: 20px;">$&</ul>');
                    }
                    
                    return html;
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

    // Enhanced Responsive Graph Components with optimized scaling
    Component {
        id: responsiveBarGraph

        ScrollView {
            id: responsiveBarScrollView
            anchors.fill: parent
            clip: true
            
            property int optimalItemHeight: Math.max(80, Math.min(120, height / Math.max(1, getParameterData(parent.graphParameters || []).length)))

            Item {
                width: responsiveBarScrollView.width
                implicitHeight: responsiveBarColumnLayout.implicitHeight + 40

                ColumnLayout {
                    id: responsiveBarColumnLayout
                    anchors.left: parent.left
                    anchors.right: parent.right
                    anchors.top: parent.top
                    anchors.margins: Style.defaultPadding
                    spacing: Style.defaultPadding
                    
                    Repeater {
                        model: {
                            var loader = responsiveBarScrollView.parent;
                            var params = loader.graphParameters || [];
                            return getParameterData(params);
                        }
                        
                        delegate: Rectangle {
                            Layout.fillWidth: true
                            Layout.preferredHeight: responsiveBarScrollView.optimalItemHeight
                            color: "transparent"
                            radius: Style.borderRadius / 2
                            border.color: Style.panel.borderColor
                            border.width: 1

                            RBarGraph {
                                anchors.fill: parent
                                anchors.margins: Style.smallPadding
                                title: modelData ? (modelData.param || "") : ""
                                value: modelData ? (modelData.currentValue || 0) : 0
                                minValue: modelData ? (modelData.lowerBound || 0) : 0
                                maxValue: modelData ? (modelData.upperBound || 1) : 1
                                color: modelData && modelData.isWithinBounds ? "#4CAF50" : "#F44336"
                                
                                // Responsive text scaling
                                property real scaleFactor: Math.min(1.0, responsiveBarScrollView.width / 400)
                            }
                        }
                    }
                }
            }
        }
    }

    Component {
        id: responsiveRadarCanvas

        Rectangle {
            anchors.fill: parent
            clip: true
            color: "transparent"
            border.color: Style.panel.borderColor
            border.width: 1
            radius: Style.borderRadius

            RadarCanvas {
                anchors.fill: parent
                anchors.margins: Style.defaultPadding
                
                values: {
                    var loader = parent.parent;
                    var params = loader.graphParameters || [];
                    var data = getParameterData(params);
                    if (!data || data.length === 0) return [];
                    return data.map((item) => {
                        return item.currentValue !== undefined ? item.currentValue : 0.5;
                    });
                }
                
                labels: {
                    var loader = parent.parent;
                    var params = loader.graphParameters || [];
                    var data = getParameterData(params);
                    if (!data || data.length === 0) return [];
                    return data.map((item) => item.param || "");
                }
                
                // Responsive scaling based on container size
                property real responsiveScale: Math.min(1.0, Math.min(width / 300, height / 300))
            }
        }
    }

    Component {
        id: responsiveGaugeCanvas

        ScrollView {
            anchors.fill: parent
            clip: true
            
            property int itemsPerRow: Math.max(1, Math.floor(width / 200))
            property int optimalItemHeight: Math.max(120, Math.min(180, (height - 40) / Math.ceil(getParameterData(parent.graphParameters || []).length / itemsPerRow)))

            Item {
                width: parent.width
                implicitHeight: responsiveGaugeGrid.implicitHeight + 40

                GridLayout {
                    id: responsiveGaugeGrid
                    anchors.left: parent.left
                    anchors.right: parent.right
                    anchors.top: parent.top
                    anchors.margins: Style.defaultPadding
                    
                    columns: parent.parent.itemsPerRow
                    rowSpacing: Style.defaultPadding
                    columnSpacing: Style.defaultPadding

                    Repeater {
                        model: {
                            var loader = responsiveGaugeGrid.parent.parent.parent.parent;
                            var params = loader.graphParameters || [];
                            return getParameterData(params);
                        }
                        
                        delegate: Rectangle {
                            Layout.fillWidth: true
                            Layout.preferredHeight: parent.parent.parent.optimalItemHeight
                            color: "transparent"
                            radius: Style.borderRadius / 2
                            border.color: Style.panel.borderColor
                            border.width: 1

                            GaugeGraph {
                                anchors.fill: parent
                                anchors.margins: Style.smallPadding
                                title: modelData ? (modelData.param || "") : ""
                                value: modelData ? (modelData.currentValue || 0) : 0
                                minValue: modelData ? (modelData.lowerBound || 0) : 0
                                maxValue: modelData ? (modelData.upperBound || 1) : 1
                                
                                // Responsive text scaling
                                property real scaleFactor: Math.min(1.0, parent.width / 150)
                            }
                        }
                    }
                }
            }
        }
    }

    Component {
        id: responsiveTrafficLightCanvas

        ScrollView {
            anchors.fill: parent
            clip: true
            
            property int itemsPerRow: Math.max(1, Math.floor(width / 180))
            property int optimalItemHeight: Math.max(100, Math.min(160, (height - 40) / Math.ceil(getParameterData(parent.graphParameters || []).length / itemsPerRow)))

            Item {
                width: parent.width
                implicitHeight: responsiveTrafficGrid.implicitHeight + 40

                GridLayout {
                    id: responsiveTrafficGrid
                    anchors.left: parent.left
                    anchors.right: parent.right
                    anchors.top: parent.top
                    anchors.margins: Style.defaultPadding
                    
                    columns: parent.parent.itemsPerRow
                    rowSpacing: Style.defaultPadding
                    columnSpacing: Style.defaultPadding

                    Repeater {
                        model: {
                            var loader = responsiveTrafficGrid.parent.parent.parent.parent;
                            var params = loader.graphParameters || [];
                            return getParameterData(params);
                        }
                        
                        delegate: Rectangle {
                            Layout.fillWidth: true
                            Layout.preferredHeight: parent.parent.parent.optimalItemHeight
                            color: "transparent"
                            radius: Style.borderRadius / 2
                            border.color: Style.panel.borderColor
                            border.width: 1

                            TrafficLight {
                                anchors.fill: parent
                                anchors.margins: Style.smallPadding
                                title: modelData ? (modelData.param || "") : ""
                                value: modelData ? (modelData.currentValue || 0) : 0
                                goodThreshold: modelData ? (modelData.upperBound || 0.8) : 0.8
                                acceptableThreshold: modelData ? (modelData.lowerBound || 0.6) : 0.6
                                
                                // Responsive scaling
                                property real scaleFactor: Math.min(1.0, parent.width / 120)
                            }
                        }
                    }
                }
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