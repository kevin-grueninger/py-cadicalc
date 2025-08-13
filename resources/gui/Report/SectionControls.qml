pragma ComponentBehavior: Bound
import QtQuick 2.15
import QtQuick.Controls 2.15
import QtQuick.Layouts 1.15
import "../Base" as Base

Rectangle {
    id: sectionControls
    
    property string sectionName: ""
    property string sectionType: "graph"
    property var sectionId: undefined
    
    signal sectionNameChanged(string newName)
    signal sectionTypeChanged(string newType)
    signal deleteRequested()
    signal cycleSectionType()
    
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
            
            Base.CTextField {
                id: sectionNameField
                anchors.fill: parent
                anchors.margins: 2
                placeholderText: "Section Name"
                text: sectionControls.sectionName
                background: Rectangle { color: "transparent" }
                
                onTextChanged: {
                    sectionControls.sectionName = text;
                    sectionControls.sectionNameChanged(text);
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
            
            Base.CButton {
                id: toggleSectionTypeButton
                anchors.fill: parent
                anchors.margins: 1
                text: getSectionTypeButtonText()
                background: Rectangle { color: "transparent" }
                onClicked: sectionControls.cycleSectionType()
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
                    color: sectionControls.sectionType === "graph" ? Style.accentColor : Style.borderColor
                    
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
                    color: sectionControls.sectionType === "text" ? Style.accentColor : Style.borderColor
                    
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
                    color: sectionControls.sectionType === "score" ? Style.accentColor : Style.borderColor
                    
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
            
            Base.CButton {
                id: deleteSectionButton
                anchors.fill: parent
                text: "×"
                font.pixelSize: 16
                font.bold: true
                background: Rectangle { color: "transparent" }
                onClicked: sectionControls.deleteRequested()
            }
        }
    }
    
    function getSectionTypeButtonText() {
        switch (sectionControls.sectionType) {
            case "graph": return "📊 Graph"
            case "text": return "📝 Text"
            case "score": return "🎯 Score"
            default: return "Switch Type"
        }
    }
    
    function setSectionType(newType) {
        if (sectionControls.sectionType !== newType) {
            sectionControls.sectionType = newType;
            sectionControls.sectionTypeChanged(newType);
        }
    }
}
