pragma ComponentBehavior: Bound
import QtQuick 2.15
import QtQuick.Controls 2.15
import QtQuick.Layouts 1.15
import "../Base" as Base

Rectangle {
    id: reportSection
    
    property var sectionId: undefined
    property string sectionName: ""
    property string sectionType: "graph"
    property ListView parentListView: null
    
    signal deleteRequested(var id)
    signal sectionChanged(var section)
    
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
    ResizeHandle {
        id: resizeHandle
        targetItem: reportSection
        parentListView: reportSection.parentListView
    }
    
    ColumnLayout {
        id: sectionLayout
        anchors.fill: parent
        anchors.margins: Style.defaultMargin
        anchors.bottomMargin: Style.defaultMargin + 10
        spacing: Style.smallPadding

        // Enhanced Section Controls with better layout
        SectionControls {
            id: sectionControls
            sectionId: reportSection.sectionId
            sectionName: reportSection.sectionName
            sectionType: reportSection.sectionType
            
            onSectionNameChanged: function(newName) {
                reportSection.sectionName = newName;
                reportSection.sectionChanged({
                    id: reportSection.sectionId,
                    name: newName,
                    type: reportSection.sectionType
                });
            }
            
            onSectionTypeChanged: function(newType) {
                setSectionType(newType);
            }
            
            onDeleteRequested: {
                reportSection.deleteRequested(reportSection.sectionId);
            }
            
            onCycleSectionType: {
                cycleSectionType();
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
                    source = "../ScoreReportSection.qml"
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
            reportSection.sectionChanged({
                id: reportSection.sectionId,
                name: reportSection.sectionName,
                type: newType
            });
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
                    graphSelectorComponent : textEditorComponent
                    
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
    
    // Graph Selector Component Reference
    Component {
        id: graphSelectorComponent
        GraphSelector {
            onParametersChanged: function(newParameters) {
                // Handle parameter changes if needed
                console.log("Parameters changed:", newParameters);
            }
        }
    }
    
    // Text Editor Component Reference
    Component {
        id: textEditorComponent
        TextEditor {
            onTextChanged: function(newText) {
                // Handle text changes if needed
                console.log("Text changed:", newText);
            }
        }
    }
}
