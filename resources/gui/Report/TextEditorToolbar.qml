pragma ComponentBehavior: Bound
import QtQuick 2.15
import QtQuick.Controls 2.15
import QtQuick.Layouts 1.15
import "../Base" as Base

Rectangle {
    id: toolbar
    
    property var textEditor: null
    property bool previewMode: false
    
    signal previewModeChanged(bool mode)
    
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

            // Bold, Italic, Underline format buttons
            FormatButton {
                text: "B"
                tooltip: "Bold (**text**)"
                font.bold: true
                isActive: textEditor && isFormatActive("bold")
                onClicked: toggleFormat("**", "bold")
            }

            FormatButton {
                text: "I"
                tooltip: "Italic (*text*)"
                font.italic: true
                isActive: textEditor && isFormatActive("italic")
                onClicked: toggleFormat("*", "italic")
            }

            FormatButton {
                text: "U"
                tooltip: "Underline (_text_)"
                font.underline: true
                isActive: textEditor && isFormatActive("underline")
                onClicked: toggleFormat("_", "underline")
            }

            ToolbarSeparator {}

            // Header format buttons
            Repeater {
                model: [
                    {text: "H1", format: "# ", tooltip: "Header 1 (# text)", width: 28},
                    {text: "H2", format: "## ", tooltip: "Header 2 (## text)", width: 28}
                ]

                FormatButton {
                    width: modelData.width
                    text: modelData.text
                    font.bold: true
                    font.pixelSize: Style.fontSizeSmall - 1
                    tooltip: modelData.tooltip
                    onClicked: insertFormat(modelData.format)
                }
            }

            ToolbarSeparator {}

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

                    FormatButton {
                        width: 18
                        height: 20
                        text: "A⁻"
                        font.pixelSize: Style.fontSizeSmall - 2
                        font.bold: true
                        tooltip: translate.tr("k_decrease_font_size")
                        onClicked: adjustFontSize(-1)
                    }

                    Text {
                        text: textEditor ? Math.round(textEditor.font.pixelSize) : 12
                        font.pixelSize: Style.fontSizeSmall - 1
                        color: Style.textColorDisabled
                        horizontalAlignment: Text.AlignHCenter
                        Layout.preferredWidth: 18
                    }

                    FormatButton {
                        width: 18
                        height: 20
                        text: "A⁺"
                        font.pixelSize: Style.fontSizeSmall - 2
                        font.bold: true
                        tooltip: translate.tr("k_increase_font_size")
                        onClicked: adjustFontSize(1)
                    }
                }
            }

            ToolbarSeparator {}

            // Bullet point and list controls
            Repeater {
                model: [
                    {text: "•", format: "- ", tooltip: "Bullet Point (- text)", icon: "•", width: 24},
                    {text: "1.", format: "1. ", tooltip: "Numbered List (1. text)", icon: "1.", width: 26},
                    {text: "☐", format: "- [ ] ", tooltip: "Checkbox (- [ ] text)", icon: "☐", width: 24}
                ]

                FormatButton {
                    width: modelData.width
                    text: modelData.icon
                    font.pixelSize: Style.fontSizeSmall - 1
                    tooltip: modelData.tooltip
                    onClicked: insertListItem(modelData.format)
                }
            }

            ToolbarSeparator {}

            // Preview/Edit toggle
            FormatButton {
                width: 50
                text: toolbar.previewMode ? "Edit" : "Preview"
                font.pixelSize: Style.fontSizeSmall - 1
                onClicked: {
                    toolbar.previewMode = !toolbar.previewMode;
                    toolbar.previewModeChanged(toolbar.previewMode);
                }
            }

            // Spacer to push character count to the right
            Item {
                Layout.fillWidth: true
                Layout.minimumWidth: 10
            }

            // Character count
            Text {
                text: textEditor ? (textEditor.length + " chars") : "0 chars"
                font.pixelSize: Style.fontSizeSmall - 1
                color: Style.textColorDisabled
            }
        }
    }

    function insertFormat(formatString) {
        if (!textEditor) return;
        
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

    function toggleFormat(formatString, formatType) {
        if (!textEditor) return;
        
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
        if (!textEditor) return;
        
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
        if (!textEditor) return;
        
        var newSize = textEditor.currentFontSize + (delta * 2);
        
        // Clamp font size between reasonable limits
        if (newSize >= 8 && newSize <= 32) {
            textEditor.currentFontSize = newSize;
            textEditor.updateFontSize();
        }
    }

    function insertListItem(formatString) {
        if (!textEditor) return;
        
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

    // Format Button Component
    component FormatButton: Rectangle {
        property string text: ""
        property string tooltip: ""
        property bool isActive: false
        property alias font: buttonText.font
        
        signal clicked()
        
        width: 26
        height: 26
        color: {
            if (buttonArea.pressed) return Style.accentColor;
            if (isActive) return Qt.lighter(Style.accentColor, 1.3);
            if (buttonArea.hovered) return Style.highlightColor;
            return Style.button.backgroundColor;
        }
        radius: Style.borderRadius / 2
        border.color: isActive ? Style.accentColor : Style.borderColor
        border.width: 1

        Behavior on color { ColorAnimation { duration: 150 } }
        Behavior on border.color { ColorAnimation { duration: 150 } }

        Text {
            id: buttonText
            anchors.centerIn: parent
            text: parent.text
            font.pixelSize: Style.fontSizeSmall
            color: Style.textColor
        }

        MouseArea {
            id: buttonArea
            anchors.fill: parent
            hoverEnabled: true
            onClicked: parent.clicked()
            cursorShape: Qt.PointingHandCursor
        }

        ToolTip {
            visible: buttonArea.containsMouse && tooltip !== ""
            text: tooltip
            delay: 500
        }
    }

    // Toolbar Separator Component
    component ToolbarSeparator: Rectangle {
        width: 1
        height: 20
        color: Style.borderColor
        opacity: 0.5
    }
}
