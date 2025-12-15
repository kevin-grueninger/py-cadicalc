pragma ComponentBehavior: Bound
import Gui 1.0
import QtQuick 2.15
import QtQuick.Controls 2.15
import QtQuick.Layouts 1.15
import Qt.labs.platform 1.1

Rectangle {
    id: report
    objectName: "reportMain"  // Add this for component discovery
    
    property alias graphListModel: listModel
    property string reportTitle: ""
    property string reportAuthor: ""
    property bool isExporting: false
    
    // Add score integration properties
    property bool showScoreSection: true
    property var currentScoreResults: null

    ListModel {
        id: listModel
    }

    // HTML Export Dialog
    FileDialog {
        id: htmlExportDialog
        title: "Export Report as HTML"
        fileMode: FileDialog.SaveFile
        nameFilters: ["HTML Document (*.html)", "All Files (*)"]
        defaultSuffix: "html"
        onAccepted: {
            exportToHTML(currentFile);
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
            sectionType: "graph",
            sectionHeight: 300,
            imageSource: "",
            imageFileName: "",
            content: null  // Initialize content property for all section types
        };
        listModel.append(newSection);
    }

    function exportToHTML(fileUrl) {
        isExporting = true;
        try {
            // Collect all report data
            const reportData = collectReportData();
            
            // Debug: Log the report data to see what's being sent
            console.log("Exporting report data:", JSON.stringify(reportData, null, 2));
            
            // Use mainBridge to export to HTML (first milestone for report export)
            if (mainBridge && mainBridge.export_report_to_html) {
                mainBridge.export_report_to_html(JSON.stringify(reportData), fileUrl);
            } else {
                console.warn("HTML export functionality not available");
            }
        } catch (error) {
            console.error("Error exporting to HTML:", error);
        } finally {
            isExporting = false;
        }
    }

    function collectReportData() {
        const sections = [];
        for (let i = 0; i < listModel.count; i++) {
            const section = listModel.get(i);
            const content = getSectionContent(section.sectionId);
            const sectionData = {
                id: section.sectionId,
                name: section.sectionName,
                type: section.sectionType,
                content: content
            };

            if (section.sectionType === "image") {
                sectionData.imageSource = section.imageSource || (content && content.imageSource) || "";
                sectionData.imageFileName = section.imageFileName || (content && content.imageFileName) || "";
            }

            sections.push(sectionData);
        }
        
        return {
            title: reportTitle || "Medical Report",
            author: reportAuthor || "System Generated",
            date: new Date().toLocaleDateString(),
            sections: sections
        };
    }

    function getSectionContent(sectionId) {
        for (let i = 0; i < listModel.count; i++) {
            const item = listModel.get(i);
            if (item.sectionId === sectionId) {
                // Debug: log the content being retrieved
                console.log("getSectionContent for", sectionId, "type:", item.sectionType, "content:", item.content);
                
                // Return whatever content is stored in the model
                if (item.content !== undefined && item.content !== null) {
                    // For strings, check if it's JSON-serialized content (graph/score sections)
                    if (typeof item.content === 'string' && item.content !== "") {
                        // Try to parse as JSON (for graph/score sections stored as JSON strings)
                        if (item.sectionType === "graph" || item.sectionType === "score") {
                            try {
                                const parsed = JSON.parse(item.content);
                                console.log("Parsed JSON content for", item.sectionType, "section");
                                return parsed;
                            } catch (e) {
                                // Not valid JSON, return as plain text
                                console.log("Content is not JSON, returning as text");
                                return item.content;
                            }
                        }
                        // For text sections, return the string directly
                        return item.content;
                    }
                    // For objects (images), return as-is
                    if (typeof item.content === 'object') {
                        // Convert to plain JavaScript object to ensure proper serialization
                        try {
                            // Parse and stringify to ensure it's a plain object
                            const contentStr = JSON.stringify(item.content);
                            const parsed = JSON.parse(contentStr);
                            console.log("Returning parsed object content:", contentStr);
                            return parsed;
                        } catch (e) {
                            console.warn("Failed to serialize content for section", sectionId, ":", e);
                            return item.content;
                        }
                    }
                }
                
                // Fallback for image type
                if (item.sectionType === "image") {
                    return {
                        imageSource: item.imageSource || "",
                        imageFileName: item.imageFileName || ""
                    };
                }
                
                // Fallback for graph type - return empty graph content structure
                if (item.sectionType === "graph") {
                    console.log("Graph section has no content saved, returning empty structure");
                    return {
                        graphType: "Bar",
                        selectedParameters: [],
                        customParameters: [],
                        parameterOverrides: {},
                        parameterData: []
                    };
                }
                
                // Fallback message
                return "No content available for this section";
            }
        }
        return "Section not found";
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
                        id: htmlExportButton
                        text: translate.tr("k_export_html") || qsTr("Export HTML")
                        enabled: listModel.count > 0 && !isExporting
                        onClicked: htmlExportDialog.open()
                        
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
                height: modelData.sectionHeight || 300
                
                sectionId: modelData.sectionId
                sectionName: modelData.sectionName || ""
                sectionType: modelData.sectionType || "graph"
                imageSource: modelData.imageSource || ""
                imageFileName: modelData.imageFileName || ""
                
                onHeightChanged: {
                    if (height !== modelData.sectionHeight) {
                        updateModelProperty("sectionHeight", height);
                    }
                }
                
                onDeleteRequested: function(id) {
                    report.deleteSection(id);
                }
            }
        }
    }


    // Enhanced Section Component with better controls and responsive design
    component EnhancedSection: Rectangle {
        id: reportSection
        objectName: "reportSection"
        
        property var sectionId: undefined
        property string sectionName: ""
        property string sectionType: "graph"
    property string imageSource: ""
    property string imageFileName: ""
        
        signal deleteRequested(var id)
        
        // Height is set by delegate from model, default used as fallback
        implicitHeight: 300
        color: Style.backgroundColor
        border.color: Style.borderColor
        border.width: 1
        radius: Style.borderRadius

        function sectionModelIndex() {
            for (let i = 0; i < listModel.count; i++) {
                const item = listModel.get(i);
                if (item.sectionId === reportSection.sectionId) {
                    return i;
                }
            }
            return -1;
        }

        function updateModelProperty(propertyName, value) {
            const index = sectionModelIndex();
            if (index !== -1) {
                listModel.setProperty(index, propertyName, value);
            }
        }

        function setImageData(sourceUrl, fileName) {
            if (!sourceUrl) {
                return;
            }
            const normalizedUrl = normalizeFileUrl(sourceUrl);
            if (!isSupportedImage(normalizedUrl)) {
                console.warn("Unsupported image type dropped:", normalizedUrl);
                return;
            }
            reportSection.imageSource = normalizedUrl;
            reportSection.imageFileName = fileName || extractFileName(normalizedUrl);
            updateModelProperty("imageSource", reportSection.imageSource);
            updateModelProperty("imageFileName", reportSection.imageFileName);
            updateModelProperty("content", {
                imageSource: reportSection.imageSource,
                imageFileName: reportSection.imageFileName
            });
        }

        function clearImageData() {
            reportSection.imageSource = "";
            reportSection.imageFileName = "";
            updateModelProperty("imageSource", "");
            updateModelProperty("imageFileName", "");
            updateModelProperty("content", {});
        }

        function extractFileName(url) {
            if (!url) {
                return "";
            }
            const trimmed = url.replace(/^file:\/+/i, "");
            const parts = trimmed.split(/[\\/]/);
            if (!parts.length) {
                return "";
            }
            return decodeURIComponent(parts[parts.length - 1]);
        }

        function normalizeFileUrl(url) {
            if (!url) {
                return "";
            }
            if (url.startsWith("file:")) {
                return url;
            }
            if (url.startsWith("qrc:")) {
                return url;
            }
            if (url.match(/^https?:/)) {
                return url;
            }
            const cleaned = url.replace(/\\/g, "/");
            if (cleaned.startsWith("/")) {
                return "file://" + cleaned;
            }
            return "file:///" + cleaned;
        }

        function isSupportedImage(url) {
            if (!url) {
                return false;
            }
            return /\.(png|jpe?g|bmp|gif|svg)$/i.test(url);
        }
        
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
                        if (newHeight >= 200 && newHeight <= 800) {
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
                                reportSection.updateModelProperty("sectionName", text);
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
                                color: reportSection.sectionType === "image" ? Style.accentColor : Style.borderColor

                                MouseArea {
                                    anchors.fill: parent
                                    onClicked: setSectionType("image")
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
                
                onLoaded: {
                    // For score sections, set up the save callback
                    if (reportSection.sectionType === "score" && item) {
                        console.log("Setting up score content callback for section", reportSection.sectionId);
                        item.onContentChanged = function(scoreData) {
                            console.log("Score content changed, saving to model:", JSON.stringify(scoreData, null, 2));
                            reportSection.updateModelProperty("content", scoreData);
                        };
                    }
                }
                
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
                case "image": return "🖼️ Image"
                default: return "Switch Type"
            }
        }
        
        function setSectionType(newType) {
            if (reportSection.sectionType !== newType) {
                reportSection.sectionType = newType;
                reportSection.updateModelProperty("sectionType", reportSection.sectionType);
                contentLoader.updateContent();
            }
        }
        
        function cycleSectionType() {
            switch (reportSection.sectionType) {
                case "graph":
                    setSectionType("text");
                    break;
                case "text":
                    setSectionType("image");
                    break;
                case "image":
                    setSectionType("score");
                    break;
                case "score":
                    setSectionType("graph");
                    break;
                default:
                    setSectionType("graph");
            }
        }
        
        // Enhanced Switch Component with improved text editing and responsive design
        Component {
            id: enhancedSwitchComponent
            
            Rectangle {
                id: switchContainer
                anchors.fill: parent
                color: "transparent"
                
                property string currentType: reportSection.sectionType
                
                // Smooth transition between graph and text modes
                Behavior on opacity {
                    NumberAnimation { duration: 200 }
                }
                
                Loader {
                    id: contentSwitchLoader
                    anchors.fill: parent
                    
                    sourceComponent: {
                        switch (reportSection.sectionType) {
                            case "graph":
                                return enhancedGraphSelector;
                            case "text":
                                return enhancedTextEditor;
                            case "image":
                                return imageDropComponent;
                            default:
                                return enhancedTextEditor;
                        }
                    }
                    
                    onLoaded: {
                        // Set up save callback for graph sections
                        if (reportSection.sectionType === "graph" && item) {
                            console.log("Setting up graph save callback for section", reportSection.sectionId);
                            item.saveCallback = function(graphContent) {
                                console.log("Graph callback triggered, saving content");
                                // Serialize as JSON string - ListModel cannot store complex nested objects
                                const contentString = JSON.stringify(graphContent);
                                console.log("Serialized graph content:", contentString.substring(0, 200));
                                reportSection.updateModelProperty("content", contentString);
                            };
                            // Trigger initial save now that callback is set
                            item.saveGraphContent();
                        }
                    }
                        
                    Behavior on opacity {
                        NumberAnimation { duration: 150 }
                    }
                }
                
                onCurrentTypeChanged: {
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
                objectName: "graphSelector"
                property var graphList: ["Bar", "Radar", "Gauge", "TrafficLight"]
                property var selectedParameters: []
                property var customParameters: []  // Array of custom parameter objects
                property var parameterOverrides: ({})  // Object mapping param keys to override values
                fillParentWidth: true
                fillParentHeight: true
                
                // Callback to save content to parent - set by parent Loader
                property var saveCallback: null
                
                // Save content when component is ready and whenever properties change
                Component.onCompleted: {
                    // Initial save with delay to ensure component is fully loaded
                    saveContentTimer.start();
                }
                
                Timer {
                    id: saveContentTimer
                    interval: 100
                    onTriggered: graphSelector.saveGraphContent()
                }
                
                // Helper to check if a parameter is custom
                function isCustomParameter(paramKey) {
                    return customParameters.some(p => p.param === paramKey);
                }
                
                // Helper to check if a parameter has overrides
                function hasOverride(paramKey) {
                    return parameterOverrides.hasOwnProperty(paramKey);
                }
                
                // Add a custom parameter
                function addCustomParameter(paramData) {
                    customParameters.push(paramData);
                    customParametersChanged();
                    if (selectedParameters.indexOf(paramData.param) === -1) {
                        selectedParameters.push(paramData.param);
                        selectedParametersChanged();
                    }
                }
                
                // Remove a custom parameter
                function removeCustomParameter(paramKey) {
                    const idx = customParameters.findIndex(p => p.param === paramKey);
                    if (idx !== -1) {
                        customParameters.splice(idx, 1);
                        customParametersChanged();
                    }
                    const selIdx = selectedParameters.indexOf(paramKey);
                    if (selIdx !== -1) {
                        selectedParameters.splice(selIdx, 1);
                        selectedParametersChanged();
                    }
                }
                
                // Set override for a loaded parameter
                function setParameterOverride(paramKey, overrideData) {
                    parameterOverrides[paramKey] = overrideData;
                    parameterOverridesChanged();
                }
                
                // Remove override for a parameter
                function removeParameterOverride(paramKey) {
                    delete parameterOverrides[paramKey];
                    parameterOverridesChanged();
                }

                // Save graph content to the model for export
                function saveGraphContent() {
                    // Guard: ensure graphTypeSelector is available
                    if (!graphTypeSelector || typeof graphTypeSelector.currentText === 'undefined') {
                        console.log("saveGraphContent: graphTypeSelector not ready yet");
                        return;
                    }
                    
                    // Guard: ensure saveCallback is set
                    if (!saveCallback) {
                        console.log("saveGraphContent: saveCallback not set yet");
                        return;
                    }
                    
                    // Get the actual parameter data for export
                    const paramData = report.getParameterData(selectedParameters, customParameters, parameterOverrides);
                    
                    const graphContent = {
                        graphType: graphTypeSelector.currentText || "Bar",
                        selectedParameters: selectedParameters.slice(), // Copy array
                        customParameters: JSON.parse(JSON.stringify(customParameters)), // Deep copy
                        parameterOverrides: JSON.parse(JSON.stringify(parameterOverrides)), // Deep copy
                        parameterData: paramData // Include actual values for export
                    };
                    console.log("Saving graph content:", JSON.stringify(graphContent, null, 2));
                    saveCallback(graphContent);
                }

                // Watch for property changes and save content
                onSelectedParametersChanged: saveGraphContent()
                onCustomParametersChanged: saveGraphContent()
                onParameterOverridesChanged: saveGraphContent()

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
                                    objectName: "graphTypeSelector"
                                    anchors.fill: parent
                                    anchors.margins: 2
                                    model: graphSelector.graphList
                                    currentIndex: 0
                                    background: Rectangle { color: "transparent" }
                                    onCurrentIndexChanged: {
                                        console.log("Selected graph type:", graphTypeSelector.currentText);
                                        graphSelector.saveGraphContent(); // Save when graph type changes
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
                                    objectName: "selectParametersButton"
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
                                    objectName: "paramCountText"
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
                        id: parameterTagsScroll
                        Layout.fillWidth: true
                        Layout.minimumHeight: selectedParameters.length > 0 ? 34 : 0
                        Layout.maximumHeight: 100
                        Layout.preferredHeight: selectedParameters.length > 0 ? 
                            Math.min(100, parameterTagsFlow.implicitHeight + 8) : 0
                        visible: selectedParameters.length > 0
                        clip: true
                        ScrollBar.horizontal.policy: ScrollBar.AlwaysOff
                        ScrollBar.vertical.policy: ScrollBar.AsNeeded

                        Flow {
                            id: parameterTagsFlow
                            width: parameterTagsScroll.availableWidth
                            spacing: Style.smallMargin
                            
                            Repeater {
                                model: selectedParameters

                                Rectangle {
                                    required property var modelData
                                    required property int index
                                    
                                    property bool isCustom: graphSelector.isCustomParameter(modelData)
                                    property bool isOverridden: graphSelector.hasOverride(modelData)
                                    
                                    width: Math.min(paramText.implicitWidth + (isCustom ? 30 : 20), 160)
                                    height: 26
                                    color: isCustom ? "#8B5CF6" : (isOverridden ? "#F59E0B" : Style.accentColor)
                                    radius: 13
                                    border.color: Style.borderColor
                                    border.width: 1
                                    
                                    // Hover effect
                                    MouseArea {
                                        id: paramHoverArea
                                        anchors.fill: parent
                                        hoverEnabled: true
                                        onEntered: parent.color = Qt.darker(parent.isCustom ? "#8B5CF6" : (parent.isOverridden ? "#F59E0B" : Style.accentColor), 1.1)
                                        onExited: parent.color = parent.isCustom ? "#8B5CF6" : (parent.isOverridden ? "#F59E0B" : Style.accentColor)
                                        onClicked: {
                                            if (parent.isCustom) {
                                                graphSelector.removeCustomParameter(parent.modelData);
                                            } else {
                                                var idx = selectedParameters.indexOf(parent.modelData);
                                                if (idx !== -1) {
                                                    selectedParameters.splice(idx, 1);
                                                    selectedParametersChanged();
                                                }
                                            }
                                        }
                                        cursorShape: Qt.PointingHandCursor
                                    }
                                    
                                    Text {
                                        id: paramText
                                        anchors.centerIn: parent
                                        text: (parent.isCustom ? "⚡ " : (parent.isOverridden ? "✏️ " : "")) + 
                                              (parent.modelData ? (parent.isCustom ? parent.modelData : translate.tr(parent.modelData)) : "")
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
                            objectName: "graphLoader"
                            anchors.fill: parent
                            anchors.margins: selectedParameters.length > 0 ? 8 : 0
                            
                            property var graphParameters: selectedParameters
                            property var graphCustomParams: customParameters
                            property var graphOverrides: parameterOverrides
                            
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
                    objectName: "selectParametersPopup"
                    modal: true
                    closePolicy: Popup.CloseOnPressOutside | Popup.CloseOnEscape
                    width: 480
                    height: 550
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

                            RowLayout {
                                anchors.fill: parent
                                anchors.margins: Style.smallPadding
                                
                                Text {
                                    Layout.fillWidth: true
                                    text: translate.tr("k_select_parameters_for_graph")
                                    font.bold: true
                                    font.pixelSize: Style.fontSizeMedium
                                    color: Style.textColor
                                    horizontalAlignment: Text.AlignHCenter
                                }
                                
                                Rectangle {
                                    Layout.preferredWidth: 100
                                    Layout.preferredHeight: 30
                                    color: addCustomBtn.pressed ? Style.accentColor : Style.button.backgroundColor
                                    border.color: Style.button.borderColor
                                    border.width: 1
                                    radius: Style.borderRadius / 2
                                    
                                    Text {
                                        anchors.centerIn: parent
                                        text: "➕ Custom"
                                        color: Style.textColor
                                        font.pixelSize: Style.fontSizeSmall
                                    }
                                    
                                    MouseArea {
                                        id: addCustomBtn
                                        anchors.fill: parent
                                        cursorShape: Qt.PointingHandCursor
                                        onClicked: {
                                            customParameterDialog.editMode = false;
                                            customParameterDialog.editParamKey = "";
                                            customParameterDialog.paramName = "";
                                            customParameterDialog.paramValue = "50";
                                            customParameterDialog.paramLower = "0";
                                            customParameterDialog.paramUpper = "100";
                                            customParameterDialog.paramUnit = "";
                                            customParameterDialog.open();
                                        }
                                    }
                                }
                            }
                        }
                        
                        // Custom parameters section
                        Rectangle {
                            Layout.fillWidth: true
                            Layout.preferredHeight: customParamsColumn.implicitHeight + Style.smallPadding * 2
                            visible: customParameters.length > 0
                            color: Qt.rgba(139/255, 92/255, 246/255, 0.1)
                            border.color: "#8B5CF6"
                            border.width: 1
                            radius: Style.borderRadius / 2
                            
                            ColumnLayout {
                                id: customParamsColumn
                                anchors.fill: parent
                                anchors.margins: Style.smallPadding
                                spacing: 2
                                
                                Text {
                                    text: "⚡ Custom Parameters"
                                    font.bold: true
                                    font.pixelSize: Style.fontSizeSmall
                                    color: "#8B5CF6"
                                }
                                
                                Repeater {
                                    model: customParameters
                                    
                                    Rectangle {
                                        id: customParamDelegate
                                        required property var modelData
                                        required property int index
                                        Layout.fillWidth: true
                                        height: 32
                                        color: customItemArea.containsMouse ? Style.panel.backgroundColor : "transparent"
                                        radius: Style.borderRadius / 2
                                        
                                        MouseArea {
                                            id: customItemArea
                                            anchors.fill: parent
                                            hoverEnabled: true
                                        }
                                        
                                        RowLayout {
                                            anchors.fill: parent
                                            anchors.leftMargin: Style.defaultPadding
                                            anchors.rightMargin: Style.smallPadding
                                            spacing: Style.smallPadding
                                            
                                            CheckBox {
                                                checked: selectedParameters.indexOf(customParamDelegate.modelData.param) !== -1
                                                onCheckedChanged: {
                                                    const paramKey = customParamDelegate.modelData.param;
                                                    if (checked) {
                                                        if (selectedParameters.indexOf(paramKey) === -1) {
                                                            selectedParameters.push(paramKey);
                                                            selectedParametersChanged();
                                                        }
                                                    } else {
                                                        const idx = selectedParameters.indexOf(paramKey);
                                                        if (idx !== -1) {
                                                            selectedParameters.splice(idx, 1);
                                                            selectedParametersChanged();
                                                        }
                                                    }
                                                }
                                            }
                                            
                                            Text {
                                                Layout.fillWidth: true
                                                text: customParamDelegate.modelData.param + " (" + customParamDelegate.modelData.actualCurrentValue + " " + customParamDelegate.modelData.unit + ")"
                                                color: Style.textColor
                                                font.pixelSize: Style.fontSizeSmall
                                                elide: Text.ElideRight
                                            }
                                            
                                            // Edit button
                                            Rectangle {
                                                width: 24
                                                height: 24
                                                color: editCustomBtn.containsMouse ? Style.highlightColor : "transparent"
                                                radius: 4
                                                
                                                Text {
                                                    anchors.centerIn: parent
                                                    text: "✏️"
                                                    font.pixelSize: 12
                                                }
                                                
                                                MouseArea {
                                                    id: editCustomBtn
                                                    anchors.fill: parent
                                                    hoverEnabled: true
                                                    cursorShape: Qt.PointingHandCursor
                                                    onClicked: {
                                                        const data = customParamDelegate.modelData;
                                                        customParameterDialog.editMode = true;
                                                        customParameterDialog.editParamKey = data.param;
                                                        customParameterDialog.paramName = data.param;
                                                        customParameterDialog.paramValue = String(data.actualCurrentValue);
                                                        customParameterDialog.paramLower = String(data.actualLowerValue);
                                                        customParameterDialog.paramUpper = String(data.actualUpperValue);
                                                        customParameterDialog.paramUnit = data.unit;
                                                        customParameterDialog.open();
                                                    }
                                                }
                                            }
                                            
                                            // Delete button
                                            Rectangle {
                                                width: 24
                                                height: 24
                                                color: deleteCustomBtn.containsMouse ? "#EF4444" : "transparent"
                                                radius: 4
                                                
                                                Text {
                                                    anchors.centerIn: parent
                                                    text: "×"
                                                    font.pixelSize: 14
                                                    font.bold: true
                                                    color: deleteCustomBtn.containsMouse ? "white" : Style.textColor
                                                }
                                                
                                                MouseArea {
                                                    id: deleteCustomBtn
                                                    anchors.fill: parent
                                                    hoverEnabled: true
                                                    cursorShape: Qt.PointingHandCursor
                                                    onClicked: graphSelector.removeCustomParameter(customParamDelegate.modelData.param)
                                                }
                                            }
                                        }
                                    }
                                }
                            }
                        }

                        ScrollView {
                            Layout.fillWidth: true
                            Layout.fillHeight: true
                            clip: true
                            
                            ListView {
                                id: parametersListView
                                objectName: "parametersListView"
                                model: mainBridge ? mainBridge.get_patient_keys() : []
                                spacing: 2
                                
                                delegate: Rectangle {
                                    id: loadedParamDelegate
                                    required property var modelData
                                    width: parametersListView.width
                                    height: 35
                                    color: checkBox.checked ? Style.highlightColor : 
                                           (checkBoxArea.containsMouse ? Style.panel.backgroundColor : "transparent")
                                    radius: Style.borderRadius / 2
                                    
                                    property bool hasOverride: graphSelector.hasOverride(modelData)

                                    MouseArea {
                                        id: checkBoxArea
                                        anchors.fill: parent
                                        hoverEnabled: true
                                        onClicked: checkBox.toggle()
                                    }
                                    
                                    RowLayout {
                                        anchors.fill: parent
                                        anchors.rightMargin: Style.smallPadding
                                        spacing: 0

                                        CheckBox {
                                            id: checkBox
                                            objectName: loadedParamDelegate.modelData ? "parameterCheckBox_" + loadedParamDelegate.modelData : "parameterCheckBox"
                                            Layout.fillWidth: true
                                            text: translate.tr(loadedParamDelegate.modelData) + (loadedParamDelegate.hasOverride ? " ✏️" : "")
                                            checked: selectedParameters.indexOf(loadedParamDelegate.modelData) !== -1
                                            font.pixelSize: Style.fontSizeDefault
                                            
                                            onCheckedChanged: {
                                                const key = loadedParamDelegate.modelData;
                                                if (checked) {
                                                    if (selectedParameters.indexOf(key) === -1) {
                                                        selectedParameters.push(key);
                                                        selectedParametersChanged();
                                                    }
                                                } else {
                                                    var index = selectedParameters.indexOf(key);
                                                    if (index !== -1) {
                                                        selectedParameters.splice(index, 1);
                                                        selectedParametersChanged();
                                                    }
                                                }
                                            }
                                        }
                                        
                                        // Edit/Override button
                                        Rectangle {
                                            Layout.preferredWidth: 28
                                            Layout.preferredHeight: 28
                                            color: editOverrideBtn.containsMouse ? Style.highlightColor : "transparent"
                                            radius: 4
                                            
                                            Text {
                                                anchors.centerIn: parent
                                                text: loadedParamDelegate.hasOverride ? "🔄" : "✏️"
                                                font.pixelSize: 12
                                            }
                                            
                                            MouseArea {
                                                id: editOverrideBtn
                                                anchors.fill: parent
                                                hoverEnabled: true
                                                cursorShape: Qt.PointingHandCursor
                                                onClicked: {
                                                    const paramKey = loadedParamDelegate.modelData;
                                                    const existingOverride = graphSelector.parameterOverrides[paramKey];
                                                    
                                                    // Get current values from mainBridge or fallback
                                                    let currentData = null;
                                                    if (mainBridge && mainBridge.get_parameter_info) {
                                                        try {
                                                            const response = mainBridge.get_parameter_info([paramKey]);
                                                            if (Array.isArray(response) && response.length > 0) {
                                                                currentData = response[0];
                                                            }
                                                        } catch (e) {}
                                                    }
                                                    if (!currentData) {
                                                        currentData = createPlaceholderParameterData(paramKey);
                                                    }
                                                    
                                                    // Use override values if they exist, otherwise current data
                                                    customParameterDialog.editMode = true;
                                                    customParameterDialog.isOverrideMode = true;
                                                    customParameterDialog.editParamKey = paramKey;
                                                    customParameterDialog.paramName = paramKey;
                                                    customParameterDialog.paramValue = String(existingOverride ? existingOverride.actualCurrentValue : (currentData.actualCurrentValue || 0));
                                                    customParameterDialog.paramLower = String(existingOverride ? existingOverride.actualLowerValue : (currentData.actualLowerValue || currentData.lowerBound || 0));
                                                    customParameterDialog.paramUpper = String(existingOverride ? existingOverride.actualUpperValue : (currentData.actualUpperValue || currentData.upperBound || 100));
                                                    customParameterDialog.paramUnit = existingOverride ? existingOverride.unit : (currentData.unit || "");
                                                    customParameterDialog.open();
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
                                    text: "Selected: " + selectedParameters.length + 
                                          (customParameters.length > 0 ? " (" + customParameters.length + " custom)" : "") +
                                          (Object.keys(parameterOverrides).length > 0 ? " (" + Object.keys(parameterOverrides).length + " modified)" : "")
                                    color: Style.textColor
                                    font.pixelSize: Style.fontSizeSmall
                                }

                                Item { Layout.fillWidth: true }
                                
                                Rectangle {
                                    visible: Object.keys(parameterOverrides).length > 0
                                    width: clearOverridesText.implicitWidth + 16
                                    height: 28
                                    color: clearOverridesBtn.containsMouse ? "#EF4444" : "transparent"
                                    border.color: "#EF4444"
                                    border.width: 1
                                    radius: Style.borderRadius / 2
                                    
                                    Text {
                                        id: clearOverridesText
                                        anchors.centerIn: parent
                                        text: "Clear Overrides"
                                        color: clearOverridesBtn.containsMouse ? "white" : "#EF4444"
                                        font.pixelSize: Style.fontSizeSmall
                                    }
                                    
                                    MouseArea {
                                        id: clearOverridesBtn
                                        anchors.fill: parent
                                        hoverEnabled: true
                                        cursorShape: Qt.PointingHandCursor
                                        onClicked: {
                                            graphSelector.parameterOverrides = {};
                                            parameterOverridesChanged();
                                        }
                                    }
                                }

                                CButton {
                                    text: translate.tr("k_close")
                                    onClicked: selectParametersPopup.close()
                                }
                            }
                        }
                    }
                }
                
                // Custom Parameter Dialog
                Popup {
                    id: customParameterDialog
                    modal: true
                    closePolicy: Popup.CloseOnEscape
                    width: 360
                    height: 380
                    x: (parent.width - width) / 2
                    y: (parent.height - height) / 2
                    
                    property bool editMode: false
                    property bool isOverrideMode: false
                    property string editParamKey: ""
                    property string paramName: ""
                    property string paramValue: "50"
                    property string paramLower: "0"
                    property string paramUpper: "100"
                    property string paramUnit: ""
                    
                    // Validation
                    property bool isValid: {
                        const name = paramName.trim();
                        const val = parseFloat(paramValue);
                        const lower = parseFloat(paramLower);
                        const upper = parseFloat(paramUpper);
                        
                        if (name.length === 0 && !isOverrideMode) return false;
                        if (isNaN(val) || isNaN(lower) || isNaN(upper)) return false;
                        if (lower >= upper) return false;
                        return true;
                    }
                    
                    background: Rectangle {
                        color: Style.backgroundColor
                        border.color: Style.panel.borderColor
                        border.width: 2
                        radius: Style.borderRadius
                    }
                    
                    contentItem: ColumnLayout {
                        spacing: Style.defaultPadding
                        
                        // Title
                        Text {
                            Layout.fillWidth: true
                            text: customParameterDialog.isOverrideMode ? "Override Parameter" : 
                                  (customParameterDialog.editMode ? "Edit Custom Parameter" : "Add Custom Parameter")
                            font.bold: true
                            font.pixelSize: Style.fontSizeMedium
                            color: Style.textColor
                            horizontalAlignment: Text.AlignHCenter
                        }
                        
                        // Parameter Name
                        ColumnLayout {
                            Layout.fillWidth: true
                            spacing: 4
                            visible: !customParameterDialog.isOverrideMode
                            
                            Text {
                                text: "Parameter Name"
                                font.pixelSize: Style.fontSizeSmall
                                color: Style.textColor
                            }
                            
                            CTextField {
                                id: paramNameField
                                Layout.fillWidth: true
                                placeholderText: "e.g., glucose_level"
                                text: customParameterDialog.paramName
                                enabled: !customParameterDialog.editMode
                                onTextChanged: customParameterDialog.paramName = text
                            }
                        }
                        
                        // Show name for override mode
                        Text {
                            visible: customParameterDialog.isOverrideMode
                            Layout.fillWidth: true
                            text: "Overriding: " + translate.tr(customParameterDialog.editParamKey)
                            font.pixelSize: Style.fontSizeDefault
                            font.bold: true
                            color: "#F59E0B"
                            horizontalAlignment: Text.AlignHCenter
                        }
                        
                        // Current Value
                        ColumnLayout {
                            Layout.fillWidth: true
                            spacing: 4
                            
                            Text {
                                text: "Current Value"
                                font.pixelSize: Style.fontSizeSmall
                                color: Style.textColor
                            }
                            
                            CTextField {
                                id: paramValueField
                                Layout.fillWidth: true
                                placeholderText: "50"
                                text: customParameterDialog.paramValue
                                validator: DoubleValidator { bottom: -999999; top: 999999 }
                                onTextChanged: customParameterDialog.paramValue = text
                            }
                        }
                        
                        // Lower/Upper Bounds Row
                        RowLayout {
                            Layout.fillWidth: true
                            spacing: Style.defaultPadding
                            
                            ColumnLayout {
                                Layout.fillWidth: true
                                spacing: 4
                                
                                Text {
                                    text: "Lower Bound"
                                    font.pixelSize: Style.fontSizeSmall
                                    color: Style.textColor
                                }
                                
                                CTextField {
                                    id: paramLowerField
                                    Layout.fillWidth: true
                                    placeholderText: "0"
                                    text: customParameterDialog.paramLower
                                    validator: DoubleValidator { bottom: -999999; top: 999999 }
                                    onTextChanged: customParameterDialog.paramLower = text
                                }
                            }
                            
                            ColumnLayout {
                                Layout.fillWidth: true
                                spacing: 4
                                
                                Text {
                                    text: "Upper Bound"
                                    font.pixelSize: Style.fontSizeSmall
                                    color: Style.textColor
                                }
                                
                                CTextField {
                                    id: paramUpperField
                                    Layout.fillWidth: true
                                    placeholderText: "100"
                                    text: customParameterDialog.paramUpper
                                    validator: DoubleValidator { bottom: -999999; top: 999999 }
                                    onTextChanged: customParameterDialog.paramUpper = text
                                }
                            }
                        }
                        
                        // Unit
                        ColumnLayout {
                            Layout.fillWidth: true
                            spacing: 4
                            
                            Text {
                                text: "Unit (optional)"
                                font.pixelSize: Style.fontSizeSmall
                                color: Style.textColor
                            }
                            
                            CTextField {
                                id: paramUnitField
                                Layout.fillWidth: true
                                placeholderText: "e.g., mg/dL, mmol/L"
                                text: customParameterDialog.paramUnit
                                onTextChanged: customParameterDialog.paramUnit = text
                            }
                        }
                        
                        // Validation message
                        Text {
                            Layout.fillWidth: true
                            visible: !customParameterDialog.isValid && (paramNameField.text.length > 0 || paramValueField.text.length > 0)
                            text: {
                                const lower = parseFloat(customParameterDialog.paramLower);
                                const upper = parseFloat(customParameterDialog.paramUpper);
                                if (lower >= upper) return "⚠️ Lower bound must be less than upper bound";
                                if (customParameterDialog.paramName.trim().length === 0 && !customParameterDialog.isOverrideMode) return "⚠️ Parameter name is required";
                                return "⚠️ Please enter valid numeric values";
                            }
                            color: "#EF4444"
                            font.pixelSize: Style.fontSizeSmall
                            horizontalAlignment: Text.AlignHCenter
                        }
                        
                        Item { Layout.fillHeight: true }
                        
                        // Buttons
                        RowLayout {
                            Layout.fillWidth: true
                            spacing: Style.defaultPadding
                            
                            CButton {
                                Layout.fillWidth: true
                                text: translate.tr("k_cancel")
                                onClicked: customParameterDialog.close()
                            }
                            
                            // Reset button for overrides
                            CButton {
                                Layout.fillWidth: true
                                visible: customParameterDialog.isOverrideMode && graphSelector.hasOverride(customParameterDialog.editParamKey)
                                text: "Reset to Original"
                                onClicked: {
                                    graphSelector.removeParameterOverride(customParameterDialog.editParamKey);
                                    customParameterDialog.close();
                                }
                            }
                            
                            CButton {
                                Layout.fillWidth: true
                                text: customParameterDialog.editMode ? translate.tr("k_save") : translate.tr("k_add")
                                enabled: customParameterDialog.isValid
                                onClicked: {
                                    const val = parseFloat(customParameterDialog.paramValue);
                                    const lower = parseFloat(customParameterDialog.paramLower);
                                    const upper = parseFloat(customParameterDialog.paramUpper);
                                    const range = upper - lower;
                                    const normalizedValue = range > 0 ? (val - lower) / range : 0.5;
                                    
                                    const paramData = {
                                        param: customParameterDialog.isOverrideMode ? customParameterDialog.editParamKey : customParameterDialog.paramName.trim(),
                                        paramDisplay: customParameterDialog.isOverrideMode ? customParameterDialog.editParamKey : customParameterDialog.paramName.trim(),
                                        actualCurrentValue: val,
                                        actualLowerValue: lower,
                                        actualUpperValue: upper,
                                        currentValue: Math.max(0, Math.min(1, normalizedValue)),
                                        lowerBound: lower,
                                        upperBound: upper,
                                        unit: customParameterDialog.paramUnit.trim(),
                                        isCustom: !customParameterDialog.isOverrideMode
                                    };
                                    
                                    if (customParameterDialog.isOverrideMode) {
                                        // Set override for loaded parameter
                                        graphSelector.setParameterOverride(customParameterDialog.editParamKey, paramData);
                                    } else if (customParameterDialog.editMode) {
                                        // Update existing custom parameter
                                        const idx = customParameters.findIndex(p => p.param === customParameterDialog.editParamKey);
                                        if (idx !== -1) {
                                            customParameters[idx] = paramData;
                                            customParametersChanged();
                                        }
                                    } else {
                                        // Add new custom parameter
                                        graphSelector.addCustomParameter(paramData);
                                    }
                                    
                                    customParameterDialog.isOverrideMode = false;
                                    customParameterDialog.close();
                                }
                            }
                        }
                    }
                    
                    onClosed: {
                        isOverrideMode = false;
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
                                        required property var modelData
                                        required property int index
                                        
                                        width: modelData.width
                                        height: 24
                                        color: headerButton.pressed ? Style.accentColor : 
                                               (headerButton.hovered ? Style.highlightColor : "transparent")
                                        radius: Style.borderRadius / 2
                                        border.color: Style.borderColor
                                        border.width: headerButton.hovered ? 1 : 0

                                        Text {
                                            anchors.centerIn: parent
                                            text: (parent.modelData && parent.modelData.text) ? parent.modelData.text : ""
                                            font.bold: true
                                            font.pixelSize: Style.fontSizeSmall - 1
                                            color: Style.textColor
                                        }

                                        MouseArea {
                                            id: headerButton
                                            anchors.fill: parent
                                            hoverEnabled: true
                                            onClicked: insertFormat(parent.modelData.format)
                                            cursorShape: Qt.PointingHandCursor
                                        }

                                        ToolTip {
                                            visible: headerButton.containsMouse
                                            text: parent.modelData ? (parent.modelData.tooltip || "Header") : "Header"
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
                                        required property var modelData
                                        required property int index
                                        
                                        width: modelData.width
                                        height: 24
                                        color: listButton.pressed ? Style.accentColor : 
                                               (listButton.hovered ? Style.highlightColor : "transparent")
                                        radius: Style.borderRadius / 2
                                        border.color: Style.borderColor
                                        border.width: listButton.hovered ? 1 : 0

                                        Text {
                                            anchors.centerIn: parent
                                            text: (parent.modelData && parent.modelData.icon) ? parent.modelData.icon : ""
                                            font.pixelSize: Style.fontSizeSmall - 1
                                            color: Style.textColor
                                        }

                                        MouseArea {
                                            id: listButton
                                            anchors.fill: parent
                                            hoverEnabled: true
                                            onClicked: insertListItem(parent.modelData.format)
                                            cursorShape: Qt.PointingHandCursor
                                        }

                                        ToolTip {
                                            visible: listButton.containsMouse
                                            text: parent.modelData ? (parent.modelData.tooltip || "List") : "List"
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
                                    // Save content to model
                                    reportSection.updateModelProperty("content", text);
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

        Component {
            id: imageDropComponent

            Rectangle {
                id: imageDropContainer
                color: Style.fieldBackgroundColor
                border.width: 1
                border.color: dropArea.containsDrag ? Style.accentColor : (reportSection.imageSource ? Style.borderColor : Style.panel.borderColor)
                radius: Style.borderRadius
                anchors.fill: parent

                property bool hasImage: reportSection.imageSource && reportSection.imageSource.length > 0

                Behavior on border.color {
                    ColorAnimation { duration: 150 }
                }

                FileDialog {
                    id: imageSelectDialog
                    title: qsTr("Select Image")
                    fileMode: FileDialog.OpenFile
                    nameFilters: [
                        qsTr("Image Files (*.png *.jpg *.jpeg *.bmp *.gif *.svg)"),
                        qsTr("All Files (*)")
                    ]
                    onAccepted: {
                        let chosenUrl = null;

                        if (typeof fileUrl !== "undefined" && fileUrl) {
                            chosenUrl = fileUrl;
                        } else if (currentFile) {
                            chosenUrl = currentFile;
                        }

                        if (!chosenUrl && typeof selectedFiles !== "undefined" && selectedFiles.length > 0) {
                            chosenUrl = selectedFiles[0];
                        }

                        if (chosenUrl) {
                            const normalized = chosenUrl.toString ? chosenUrl.toString() : chosenUrl;
                            imageDropContainer.processImageSource(normalized);
                        }
                    }
                }

                function processImageSource(url) {
                    if (!url) {
                        return;
                    }
                    const sourceString = url && url.toString ? url.toString() : url;
                    const normalizedUrl = reportSection.normalizeFileUrl(sourceString);
                    if (!reportSection.isSupportedImage(normalizedUrl)) {
                        console.warn("Attempted to use unsupported image:", normalizedUrl);
                        return;
                    }
                    const fileName = reportSection.extractFileName(normalizedUrl);
                    reportSection.setImageData(normalizedUrl, fileName);
                }

                MouseArea {
                    anchors.fill: parent
                    hoverEnabled: true
                    cursorShape: Qt.PointingHandCursor
                    onClicked: imageSelectDialog.open()
                }

                DropArea {
                    id: dropArea
                    anchors.fill: parent
                    onEntered: function(event) {
                        event.acceptProposedAction();
                    }
                    onPositionChanged: function(event) {
                        event.acceptProposedAction();
                    }
                    onDropped: function(event) {
                        const dropUrl = imageDropContainer.resolveDropUrl(event);
                        if (dropUrl) {
                            imageDropContainer.processImageSource(dropUrl);
                            event.acceptProposedAction();
                        }
                    }

                    function firstUrl(event) {
                        if (!event) {
                            return "";
                        }
                        if (event.urls && event.urls.length > 0) {
                            const first = event.urls[0];
                            return first && first.toString ? first.toString() : first;
                        }
                        if (event.text) {
                            return event.text;
                        }
                        return "";
                    }
                }

                function resolveDropUrl(event) {
                    const url = dropArea.firstUrl(event);
                    if (!url) {
                        return "";
                    }
                    return reportSection.normalizeFileUrl(url);
                }

                ColumnLayout {
                    anchors.centerIn: parent
                    spacing: Style.smallPadding
                    visible: !hasImage

                    Rectangle {
                        width: 64
                        height: 64
                        radius: 12
                        color: Style.panel.backgroundColor
                        border.color: Style.borderColor
                        border.width: 1

                        Text {
                            anchors.centerIn: parent
                            text: "🖼️"
                            font.pixelSize: 32
                        }
                    }

                    Text {
                        text: qsTr("Drop image here or click to select")
                        color: Style.textColor
                        font.pixelSize: Style.fontSizeDefault
                        horizontalAlignment: Text.AlignHCenter
                    }

                    Text {
                        text: qsTr("Supported: PNG, JPG, JPEG, BMP, GIF, SVG")
                        color: Style.textColorDisabled
                        font.pixelSize: Style.fontSizeSmall
                        horizontalAlignment: Text.AlignHCenter
                    }
                }

                Image {
                    id: previewImage
                    anchors.fill: parent
                    anchors.margins: Style.smallPadding
                    fillMode: Image.PreserveAspectFit
                    smooth: true
                    visible: hasImage
                    source: reportSection.imageSource
                }

                Rectangle {
                    id: removeImageButton
                    width: 28
                    height: 28
                    radius: 14
                    anchors.top: parent.top
                    anchors.right: parent.right
                    anchors.margins: Style.smallPadding
                    color: Qt.rgba(0, 0, 0, 0.6)
                    visible: hasImage

                    Text {
                        anchors.fill: parent
                        text: "×"
                        color: "white"
                        font.pixelSize: 18
                        font.bold: true
                        horizontalAlignment: Text.AlignHCenter
                        verticalAlignment: Text.AlignVCenter
                    }

                    MouseArea {
                        anchors.fill: parent
                        cursorShape: Qt.PointingHandCursor
                        onClicked: reportSection.clearImageData()
                    }
                }

                Rectangle {
                    anchors.left: parent.left
                    anchors.right: parent.right
                    anchors.bottom: parent.bottom
                    anchors.margins: Style.smallPadding
                    height: hasImage ? 28 : 0
                    radius: Style.borderRadius / 2
                    color: Qt.rgba(0, 0, 0, 0.55)
                    visible: hasImage

                    Text {
                        anchors.centerIn: parent
                        text: reportSection.imageFileName
                        color: "white"
                        font.pixelSize: Style.fontSizeSmall
                        elide: Text.ElideRight
                    }
                }
            }
        }
    }

    // Enhanced Responsive Graph Components with optimized scaling
    Component {
        id: responsiveBarGraph

        ScrollView {
            id: responsiveBarScrollView
            objectName: "responsiveBarGraphRoot"
            anchors.fill: parent
            clip: true
            
            property int optimalItemHeight: {
                const containerHeight = height > 0 ? height : 200;
                const count = barGraphRepeater ? barGraphRepeater.parameterData.length : 1;
                return Math.max(80, Math.min(120, containerHeight / Math.max(1, count)));
            }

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
                        id: barGraphRepeater
                        property var parameterData: {
                            const loader = responsiveBarScrollView.parent;
                            const params = loader && loader.graphParameters ? loader.graphParameters : [];
                            const customParams = loader && loader.graphCustomParams ? loader.graphCustomParams : [];
                            const overrides = loader && loader.graphOverrides ? loader.graphOverrides : {};
                            return getParameterData(params, customParams, overrides) || [];
                        }
                        model: parameterData.length

                        delegate: Rectangle {
                            required property int index
                            Layout.fillWidth: true
                            Layout.preferredHeight: responsiveBarScrollView.optimalItemHeight
                            color: "transparent"
                            radius: Style.borderRadius / 2
                            border.color: Style.panel.borderColor
                            border.width: 1

                            property var paramData: barGraphRepeater.parameterData[index] || null

                            RBarGraph {
                                anchors.fill: parent
                                anchors.margins: Style.smallPadding
                                title: paramData ? (paramData.paramDisplay || paramData.param || "") : ""
                                value: paramData && paramData.actualCurrentValue !== undefined ? paramData.actualCurrentValue : 0
                                minValue: paramData && paramData.actualLowerValue !== undefined ? paramData.actualLowerValue : 0
                                maxValue: paramData && paramData.actualUpperValue !== undefined ? paramData.actualUpperValue : 1
                                median: paramData && paramData.actualMedianValue !== undefined ? paramData.actualMedianValue : undefined
                                color: paramData && paramData.isWithinBounds === false ? "#F44336" : "#4CAF50"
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
            objectName: "responsiveRadarGraphRoot"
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
                    var customParams = loader.graphCustomParams || [];
                    var overrides = loader.graphOverrides || {};
                    var data = getParameterData(params, customParams, overrides);
                    if (!data || data.length === 0) return [];
                    return data.map((item) => {
                        return item.currentValue !== undefined ? item.currentValue : 0.5;
                    });
                }
                
                labels: {
                    var loader = parent.parent;
                    var params = loader.graphParameters || [];
                    var customParams = loader.graphCustomParams || [];
                    var overrides = loader.graphOverrides || {};
                    var data = getParameterData(params, customParams, overrides);
                    if (!data || data.length === 0) return [];
                    return data.map((item) => item.paramDisplay || item.param || "");
                }
            }
        }
    }

    Component {
        id: responsiveGaugeCanvas

        ScrollView {
            id: responsiveGaugeScrollView
            objectName: "responsiveGaugeGraphRoot"
            anchors.fill: parent
            clip: true
            
            property int itemsPerRow: Math.max(1, Math.floor((width > 0 ? width : 400) / 200))
            property int optimalItemHeight: {
                const containerHeight = height > 0 ? height : 200;
                const count = gaugeGraphRepeater ? gaugeGraphRepeater.parameterData.length : 1;
                const rowCount = Math.max(1, Math.ceil(count / itemsPerRow));
                return Math.max(120, Math.min(180, (containerHeight - 40) / rowCount));
            }

            Item {
                width: parent.width
                implicitHeight: responsiveGaugeGrid.implicitHeight + 40

                GridLayout {
                    id: responsiveGaugeGrid
                    anchors.left: parent.left
                    anchors.right: parent.right
                    anchors.top: parent.top
                    anchors.margins: Style.defaultPadding
                    
                    columns: (parent.parent && parent.parent.itemsPerRow) ? parent.parent.itemsPerRow : 1
                    rowSpacing: Style.defaultPadding
                    columnSpacing: Style.defaultPadding

                    Repeater {
                        id: gaugeGraphRepeater
                        property var parameterData: {
                            const loader = responsiveGaugeScrollView.parent;
                            const params = loader && loader.graphParameters ? loader.graphParameters : [];
                            const customParams = loader && loader.graphCustomParams ? loader.graphCustomParams : [];
                            const overrides = loader && loader.graphOverrides ? loader.graphOverrides : {};
                            return getParameterData(params, customParams, overrides) || [];
                        }
                        model: parameterData.length

                        delegate: Rectangle {
                            required property int index
                            Layout.fillWidth: true
                            Layout.preferredHeight: responsiveGaugeScrollView.optimalItemHeight
                            color: "transparent"
                            radius: Style.borderRadius / 2
                            border.color: Style.panel.borderColor
                            border.width: 1

                            property var paramData: gaugeGraphRepeater.parameterData[index] || null

                            GaugeGraph {
                                anchors.fill: parent
                                anchors.margins: Style.smallPadding
                                title: paramData ? (paramData.paramDisplay || paramData.param || "") : ""
                                value: paramData && paramData.actualCurrentValue !== undefined ? paramData.actualCurrentValue : 0
                                minValue: paramData && paramData.actualLowerValue !== undefined ? paramData.actualLowerValue : 0
                                maxValue: paramData && paramData.actualUpperValue !== undefined ? paramData.actualUpperValue : 1
                                median: paramData && paramData.actualMedianValue !== undefined ? paramData.actualMedianValue : undefined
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
            id: responsiveTrafficScrollView
            objectName: "responsiveTrafficLightGraphRoot"
            anchors.fill: parent
            clip: true
            
            property int itemsPerRow: Math.max(1, Math.floor((width > 0 ? width : 360) / 180))
            property int optimalItemHeight: {
                const containerHeight = height > 0 ? height : 200;
                const count = trafficGraphRepeater ? trafficGraphRepeater.parameterData.length : 1;
                const rowCount = Math.max(1, Math.ceil(count / itemsPerRow));
                return Math.max(100, Math.min(160, (containerHeight - 40) / rowCount));
            }

            Item {
                width: parent.width
                implicitHeight: responsiveTrafficGrid.implicitHeight + 40

                GridLayout {
                    id: responsiveTrafficGrid
                    anchors.left: parent.left
                    anchors.right: parent.right
                    anchors.top: parent.top
                    anchors.margins: Style.defaultPadding
                    
                    columns: (parent.parent && parent.parent.itemsPerRow) ? parent.parent.itemsPerRow : 1
                    rowSpacing: Style.defaultPadding
                    columnSpacing: Style.defaultPadding

                    Repeater {
                        id: trafficGraphRepeater
                        property var parameterData: {
                            const loader = responsiveTrafficScrollView.parent;
                            const params = loader && loader.graphParameters ? loader.graphParameters : [];
                            const customParams = loader && loader.graphCustomParams ? loader.graphCustomParams : [];
                            const overrides = loader && loader.graphOverrides ? loader.graphOverrides : {};
                            return getParameterData(params, customParams, overrides) || [];
                        }
                        model: parameterData.length

                        delegate: Rectangle {
                            required property int index
                            Layout.fillWidth: true
                            Layout.preferredHeight: responsiveTrafficScrollView.optimalItemHeight
                            color: "transparent"
                            radius: Style.borderRadius / 2
                            border.color: Style.panel.borderColor
                            border.width: 1

                            property var paramData: trafficGraphRepeater.parameterData[index] || null

                            TrafficLight {
                                anchors.fill: parent
                                anchors.margins: Style.smallPadding
                                title: paramData ? (paramData.paramDisplay || paramData.param || "") : ""
                                value: paramData && paramData.actualCurrentValue !== undefined ? paramData.actualCurrentValue : 0
                                goodThreshold: paramData && paramData.actualUpperValue !== undefined ? paramData.actualUpperValue : (paramData && paramData.upperBound !== undefined ? paramData.upperBound : 0.8)
                                acceptableThreshold: paramData && paramData.actualLowerValue !== undefined ? paramData.actualLowerValue : (paramData && paramData.lowerBound !== undefined ? paramData.lowerBound : 0.6)
                            }
                        }
                    }
                }
            }
        }
    }

    // Unified function to get parameter data that all components should use
    // Now supports custom parameters and parameter overrides from graphSelector
    function getParameterData(keys, customParams, overrides) {
        if (!keys || keys.length === 0) {
            return [];
        }
        
        // Default to empty if not provided (for backwards compatibility)
        customParams = customParams || [];
        overrides = overrides || {};
        
        // Separate custom keys from loaded keys
        const customKeys = customParams.map(p => p.param);
        const loadedKeys = keys.filter(k => !customKeys.includes(k));

        let result = [];

        // Get data for loaded parameters
        if (loadedKeys.length > 0 && mainBridge && mainBridge.get_parameter_info) {
            try {
                const response = mainBridge.get_parameter_info(loadedKeys);
                // QVariantList from Python appears as 'object' not 'array' in QML
                // Check length property instead of Array.isArray()
                if (response && response.length > 0) {
                    // Convert to array (QVariantList may not pass Array.isArray)
                    result = Array.from(response).filter((entry) => entry !== null && entry !== undefined);
                }
            } catch (error) {
                console.error("Report.qml - failed to retrieve parameter data:", error);
            }
        } else if (loadedKeys.length > 0) {
            // Log warning when get_parameter_info is not available
            console.warn("Report.qml - mainBridge.get_parameter_info not available, using fallback placeholder data. Graph values will be centered.");
        }

        if (result.length === 0 && loadedKeys.length > 0) {
            // Log warning when falling back to placeholder data
            console.warn("Report.qml - get_parameter_info returned empty, using fallback placeholder data for keys:", JSON.stringify(loadedKeys));
            result = loadedKeys.map((key) => createPlaceholderParameterData(key));
        }
        
        // Process loaded parameters with potential overrides
        let processedResult = result.map((entry, index) => {
            const key = entry.param || loadedKeys[index] || "";
            
            // Check if there's an override for this parameter
            const override = overrides[key];
            if (override) {
                // Apply override values
                const range = override.actualUpperValue - override.actualLowerValue;
                const normalizedValue = range > 0 ? (override.actualCurrentValue - override.actualLowerValue) / range : 0.5;
                
                return {
                    param: key,
                    paramDisplay: translate && translate.tr ? translate.tr(key) : key,
                    currentValue: Math.max(0, Math.min(1, normalizedValue)),
                    medianValue: 0.5,
                    lowerValue: 0,
                    upperValue: 1,
                    actualCurrentValue: override.actualCurrentValue,
                    actualMedianValue: undefined,
                    actualLowerValue: override.actualLowerValue,
                    actualUpperValue: override.actualUpperValue,
                    lowerBound: override.actualLowerValue,
                    upperBound: override.actualUpperValue,
                    isWithinBounds: override.actualCurrentValue >= override.actualLowerValue && override.actualCurrentValue <= override.actualUpperValue,
                    unit: override.unit || entry.unit || "",
                    description: entry.description || "",
                    isOverridden: true
                };
            }
            
            // No override - use original data
            const translatedLabel = translate && translate.tr ? translate.tr(key) : "";
            const actualLower = entry.actualLowerValue !== undefined ? entry.actualLowerValue : entry.lowerBound;
            const actualUpper = entry.actualUpperValue !== undefined ? entry.actualUpperValue : entry.upperBound;
            const actualMedian = entry.actualMedianValue !== undefined ? entry.actualMedianValue : entry.medianValue;
            const actualValue = entry.actualCurrentValue !== undefined ? entry.actualCurrentValue : entry.currentValue;

            return {
                param: key,
                paramDisplay: entry.paramDisplay || translatedLabel || key,
                currentValue: entry.currentValue !== undefined ? entry.currentValue : 0.5,
                medianValue: entry.medianValue !== undefined ? entry.medianValue : 0.5,
                lowerValue: entry.lowerValue !== undefined ? entry.lowerValue : 0,
                upperValue: entry.upperValue !== undefined ? entry.upperValue : 1,
                actualCurrentValue: actualValue !== undefined ? actualValue : 0,
                actualMedianValue: actualMedian !== undefined ? actualMedian : undefined,
                actualLowerValue: actualLower !== undefined ? actualLower : undefined,
                actualUpperValue: actualUpper !== undefined ? actualUpper : undefined,
                lowerBound: entry.lowerBound !== undefined ? entry.lowerBound : actualLower,
                upperBound: entry.upperBound !== undefined ? entry.upperBound : actualUpper,
                isWithinBounds: entry.isWithinBounds !== undefined ? entry.isWithinBounds : true,
                unit: entry.unit !== undefined ? entry.unit : "",
                description: entry.description !== undefined ? entry.description : "",
                isOverridden: false
            };
        });
        
        // Add custom parameters
        for (const customParam of customParams) {
            if (keys.includes(customParam.param)) {
                processedResult.push({
                    param: customParam.param,
                    paramDisplay: customParam.param,  // Use raw name for custom params
                    currentValue: customParam.currentValue !== undefined ? customParam.currentValue : 0.5,
                    medianValue: 0.5,
                    lowerValue: 0,
                    upperValue: 1,
                    actualCurrentValue: customParam.actualCurrentValue,
                    actualMedianValue: undefined,
                    actualLowerValue: customParam.actualLowerValue,
                    actualUpperValue: customParam.actualUpperValue,
                    lowerBound: customParam.lowerBound || customParam.actualLowerValue,
                    upperBound: customParam.upperBound || customParam.actualUpperValue,
                    isWithinBounds: customParam.actualCurrentValue >= customParam.actualLowerValue && customParam.actualCurrentValue <= customParam.actualUpperValue,
                    unit: customParam.unit || "",
                    description: "",
                    isCustom: true
                });
            }
        }
        
        return processedResult;
    }

    function createPlaceholderParameterData(key) {
        const info = getFallbackParameterInfo(key);
        const averageValue = info.lowerBound !== undefined && info.upperBound !== undefined
                ? (info.lowerBound + info.upperBound) / 2
                : 0;

        return {
            param: key,
            paramDisplay: translate && translate.tr ? translate.tr("k_" + key) : key,
            currentValue: 0.5,
            medianValue: 0.5,
            lowerValue: 0,
            upperValue: 1,
            actualCurrentValue: averageValue,
            actualMedianValue: averageValue,
            actualLowerValue: info.lowerBound,
            actualUpperValue: info.upperBound,
            lowerBound: info.lowerBound,
            upperBound: info.upperBound,
            isWithinBounds: true,
            unit: info.unit,
            description: info.description
        };
    }

    function getFallbackParameterInfo(key) {
        const lowerKey = (key || "").toLowerCase();
        if (lowerKey.includes("age")) {
            return { lowerBound: 18, upperBound: 100, unit: "years", description: "Patient age" };
        } else if (lowerKey.includes("bmi")) {
            return { lowerBound: 15, upperBound: 45, unit: "kg/m²", description: "Body Mass Index" };
        } else if (lowerKey.includes("egfr")) {
            return { lowerBound: 15, upperBound: 120, unit: "mL/min/1.73m²", description: "Estimated GFR" };
        } else if (lowerKey.includes("sodium")) {
            return { lowerBound: 130, upperBound: 145, unit: "mmol/L", description: "Serum sodium" };
        } else if (lowerKey.includes("nt_probnp") || lowerKey.includes("ntprobnp")) {
            return { lowerBound: 0, upperBound: 5000, unit: "ng/L", description: "NT-proBNP" };
        } else if (lowerKey.includes("troponin") || lowerKey.includes("ctn")) {
            return { lowerBound: 0, upperBound: 100, unit: "ng/L", description: "Troponin" };
        } else if (lowerKey.includes("st2")) {
            return { lowerBound: 0, upperBound: 200, unit: "ng/L", description: "ST2" };
        } else if (lowerKey.includes("systolic") || lowerKey.includes("bp")) {
            return { lowerBound: 90, upperBound: 180, unit: "mmHg", description: "Blood pressure" };
        } else if (lowerKey.includes("hemoglobin") || lowerKey.includes("hb")) {
            return { lowerBound: 8, upperBound: 18, unit: "g/dL", description: "Hemoglobin" };
        } else {
            // Generic fallback
            return { lowerBound: 0, upperBound: 100, unit: "", description: "Parameter value" };
        }
    }

}