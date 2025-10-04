pragma ComponentBehavior: Bound
import QtQuick 2.15
import QtQuick.Controls 2.15
import QtQuick.Layouts 1.15
import "../Base" as Base

Rectangle {
    id: textEditorContainer
    color: "transparent"
    
    property bool previewMode: false
    property string textContent: ""
    property alias textEditor: textEditor
    
    signal textChanged(string newText)

    ColumnLayout {
        anchors.fill: parent
        spacing: Style.smallPadding

        // Text editing toolbar with comprehensive formatting controls
        TextEditorToolbar {
            id: toolbar
            Layout.fillWidth: true
            textEditor: textEditorContainer.textEditor
            previewMode: textEditorContainer.previewMode
            onPreviewModeChanged: textEditorContainer.previewMode = previewMode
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
                    placeholderText: translate.tr("k_enter_text_content") + "\n\n" + 
                                   translate.tr("k_markdown_formatting") + "\n" +
                                   "**" + translate.tr("k_bold") + "**, *" + translate.tr("k_italic") + "*, _" + translate.tr("k_underline") + "_, # " + translate.tr("k_header") + ", - " + translate.tr("k_list_items")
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
                        textEditorContainer.textChanged(text);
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
