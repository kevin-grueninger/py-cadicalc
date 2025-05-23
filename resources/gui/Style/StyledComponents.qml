// StyledComponentsDemo.qml - A comprehensive demonstration of styled components
import QtQuick 2.15
import QtQuick.Controls 2.15
import QtQuick.Layouts 2.15
import ".." as Gui

Rectangle {
    id: styledComponentsDemo
    
    width: 800
    height: 600
    color: Style.backgroundColor
    
    // Reference to StyleLoader
    property var styleLoader: null
    
    ColumnLayout {
        anchors.fill: parent
        anchors.margins: Style.largeMargin
        spacing: Style.largeMargin
        
        // Header with theme switch
        RowLayout {
            Layout.fillWidth: true
            
            Text {
                text: "Styled Components Demo"
                font.pixelSize: Style.fontSizeTitle
                font.weight: Font.Bold
                color: Style.textColor
                Layout.fillWidth: true
            }
            
            Gui.ThemeSwitch {
                id: themeSwitch
                styleLoader: styledComponentsDemo.styleLoader
                
                onThemeChanged: {
                    console.log("Theme changed to: " + themeName)
                }
            }
        }
        
        // Components showcase
        ScrollView {
            Layout.fillWidth: true
            Layout.fillHeight: true
            
            clip: true
            
            ColumnLayout {
                width: parent.width
                spacing: Style.largeMargin
                
                // Buttons section
                Rectangle {
                    Layout.fillWidth: true
                    Layout.preferredHeight: buttonsColumn.height + Style.largePadding * 2
                    color: Style.panel.backgroundColor
                    border.color: Style.panel.borderColor
                    border.width: Style.panel.borderWidth
                    radius: Style.panel.borderRadius
                    
                    ColumnLayout {
                        id: buttonsColumn
                        anchors.fill: parent
                        anchors.margins: Style.largePadding
                        spacing: Style.defaultMargin
                        
                        Text {
                            text: "Buttons"
                            font.pixelSize: Style.fontSizeHeader
                            font.bold: true
                            color: Style.textColor
                        }
                        
                        Text {
                            text: "Standard Buttons"
                            font.pixelSize: Style.fontSizeMedium
                            color: Style.textColor
                        }
                        
                        // Standard button row
                        RowLayout {
                            spacing: Style.defaultMargin
                            
                            Gui.Button {
                                text: "Default Button"
                            }
                            
                            Gui.Button {
                                text: "Primary Button"
                                isAccent: true
                            }
                            
                            Gui.Button {
                                text: "Disabled Button"
                                enabled: false
                            }
                        }
                    }
                }
                
                // Text Fields section
                Rectangle {
                    Layout.fillWidth: true
                    Layout.preferredHeight: textFieldsColumn.height + Style.largePadding * 2
                    color: Style.panel.backgroundColor
                    border.color: Style.panel.borderColor
                    border.width: Style.panel.borderWidth
                    radius: Style.panel.borderRadius
                    
                    ColumnLayout {
                        id: textFieldsColumn
                        anchors.fill: parent
                        anchors.margins: Style.largePadding
                        spacing: Style.defaultMargin
                        
                        Text {
                            text: "Text Fields"
                            font.pixelSize: Style.fontSizeHeader
                            font.bold: true
                            color: Style.textColor
                        }
                        
                        GridLayout {
                            columns: 2
                            columnSpacing: Style.defaultMargin
                            rowSpacing: Style.defaultMargin
                            Layout.fillWidth: true
                            
                            // Default TextField
                            Text {
                                text: "Default:"
                                color: Style.textColor
                                font.pixelSize: Style.fontSizeDefault
                            }
                            
                            Gui.TextField {
                                Layout.fillWidth: true
                                placeholderText: "Enter text..."
                            }
                            
                            // Disabled TextField
                            Text {
                                text: "Disabled:"
                                color: Style.textColor
                                font.pixelSize: Style.fontSizeDefault
                            }
                            
                            Gui.TextField {
                                Layout.fillWidth: true
                                placeholderText: "Cannot edit"
                                enabled: false
                            }
                            
                            // Error TextField
                            Text {
                                text: "Error state:"
                                color: Style.textColor
                                font.pixelSize: Style.fontSizeDefault
                            }
                            
                            Gui.TextField {
                                Layout.fillWidth: true
                                text: "Invalid input"
                                hasError: true
                            }
                        }
                    }
                }
                
                // CheckBox section
                Rectangle {
                    Layout.fillWidth: true
                    Layout.preferredHeight: checkboxColumn.height + Style.largePadding * 2
                    color: Style.panel.backgroundColor
                    border.color: Style.panel.borderColor
                    border.width: Style.panel.borderWidth
                    radius: Style.panel.borderRadius
                    
                    ColumnLayout {
                        id: checkboxColumn
                        anchors.fill: parent
                        anchors.margins: Style.largePadding
                        spacing: Style.defaultMargin
                        
                        Text {
                            text: "Checkboxes"
                            font.pixelSize: Style.fontSizeHeader
                            font.bold: true
                            color: Style.textColor
                        }
                        
                        GridLayout {
                            columns: 2
                            columnSpacing: Style.largeMargin
                            rowSpacing: Style.defaultMargin
                            Layout.fillWidth: true
                            
                            Gui.CheckBox {
                                text: "Unchecked"
                                checked: false
                            }
                            
                            Gui.CheckBox {
                                text: "Checked"
                                checked: true
                            }
                            
                            Gui.CheckBox {
                                text: "Disabled Unchecked"
                                checked: false
                                enabled: false
                            }
                            
                            Gui.CheckBox {
                                text: "Disabled Checked"
                                checked: true
                                enabled: false
                            }
                        }
                    }
                }
                
                // RadioButton section
                Rectangle {
                    Layout.fillWidth: true
                    Layout.preferredHeight: radioButtonColumn.height + Style.largePadding * 2
                    color: Style.panel.backgroundColor
                    border.color: Style.panel.borderColor
                    border.width: Style.panel.borderWidth
                    radius: Style.panel.borderRadius
                    
                    ColumnLayout {
                        id: radioButtonColumn
                        anchors.fill: parent
                        anchors.margins: Style.largePadding
                        spacing: Style.defaultMargin
                        
                        Text {
                            text: "Radio Buttons"
                            font.pixelSize: Style.fontSizeHeader
                            font.bold: true
                            color: Style.textColor
                        }
                        
                        ButtonGroup {
                            id: radioGroup
                        }
                        
                        GridLayout {
                            columns: 2
                            columnSpacing: Style.largeMargin
                            rowSpacing: Style.defaultMargin
                            Layout.fillWidth: true
                            
                            ColumnLayout {
                                Layout.fillWidth: true
                                
                                Text {
                                    text: "Enabled group"
                                    color: Style.textColor
                                    font.pixelSize: Style.fontSizeDefault
                                }
                                
                                Gui.RadioButton {
                                    text: "Option 1"
                                    checked: true
                                    ButtonGroup.group: radioGroup
                                }
                                
                                Gui.RadioButton {
                                    text: "Option 2"
                                    ButtonGroup.group: radioGroup
                                }
                                
                                Gui.RadioButton {
                                    text: "Option 3"
                                    ButtonGroup.group: radioGroup
                                }
                            }
                            
                            ButtonGroup {
                                id: disabledRadioGroup
                            }
                            
                            ColumnLayout {
                                Layout.fillWidth: true
                                
                                Text {
                                    text: "Disabled group"
                                    color: Style.textColor
                                    font.pixelSize: Style.fontSizeDefault
                                }
                                
                                Gui.RadioButton {
                                    text: "Disabled Option 1"
                                    enabled: false
                                    ButtonGroup.group: disabledRadioGroup
                                }
                                
                                Gui.RadioButton {
                                    text: "Disabled Option 2"
                                    checked: true
                                    enabled: false
                                    ButtonGroup.group: disabledRadioGroup
                                }
                                
                                Gui.RadioButton {
                                    text: "Disabled Option 3"
                                    enabled: false
                                    ButtonGroup.group: disabledRadioGroup
                                }
                            }
                        }
                    }
                }
                
                // Color palettes
                Rectangle {
                    Layout.fillWidth: true
                    Layout.preferredHeight: colorPaletteColumn.height + Style.largePadding * 2
                    color: Style.panel.backgroundColor
                    border.color: Style.panel.borderColor
                    border.width: Style.panel.borderWidth
                    radius: Style.panel.borderRadius
                    
                    ColumnLayout {
                        id: colorPaletteColumn
                        anchors.fill: parent
                        anchors.margins: Style.largePadding
                        spacing: Style.defaultMargin
                        
                        Text {
                            text: "Color Palette"
                            font.pixelSize: Style.fontSizeHeader
                            font.bold: true
                            color: Style.textColor
                        }
                        
                        // Primary colors
                        Text {
                            text: "Primary Colors"
                            font.pixelSize: Style.fontSizeMedium
                            color: Style.textColor
                        }
                        
                        Row {
                            spacing: Style.smallMargin
                            Layout.fillWidth: true
                            
                            ColorSwatch {
                                colorName: "primaryColor"
                                colorValue: Style.primaryColor
                            }
                            
                            ColorSwatch {
                                colorName: "accentColor"
                                colorValue: Style.accentColor
                            }
                            
                            ColorSwatch {
                                colorName: "backgroundColor"
                                colorValue: Style.backgroundColor
                            }
                            
                            ColorSwatch {
                                colorName: "textColor"
                                colorValue: Style.textColor
                            }
                        }
                        
                        // UI colors
                        Text {
                            text: "UI Colors"
                            font.pixelSize: Style.fontSizeMedium
                            color: Style.textColor
                        }
                        
                        Row {
                            spacing: Style.smallMargin
                            Layout.fillWidth: true
                            
                            ColorSwatch {
                                colorName: "borderColor"
                                colorValue: Style.borderColor
                            }
                            
                            ColorSwatch {
                                colorName: "panel.backgroundColor"
                                colorValue: Style.panel.backgroundColor
                            }
                            
                            ColorSwatch {
                                colorName: "dangerColor"
                                colorValue: Style.dangerColor
                            }
                            
                            ColorSwatch {
                                colorName: "successColor"
                                colorValue: Style.successColor
                            }
                        }
                    }
                }
            }
        }
    }
    
    // Component for displaying color swatches
    component ColorSwatch : Rectangle {
        property string colorName: ""
        property color colorValue: "transparent"
        
        width: 80
        height: 80
        color: colorValue
        border.color: Style.borderColor
        border.width: 1
        radius: Style.borderRadius
        
        Column {
            anchors.centerIn: parent
            spacing: 4
            
            Text {
                anchors.horizontalCenter: parent.horizontalCenter
                text: colorName
                color: isDarkColor(colorValue) ? "white" : "black"
                font.pixelSize: Style.fontSizeSmall
            }
            
            Text {
                anchors.horizontalCenter: parent.horizontalCenter
                text: colorValue
                color: isDarkColor(colorValue) ? "white" : "black"
                font.pixelSize: Style.fontSizeSmall
            }
        }
        
        // Helper function to determine text color based on background
        function isDarkColor(color) {
            var r = parseInt(color.toString().substr(1, 2), 16);
            var g = parseInt(color.toString().substr(3, 2), 16);
            var b = parseInt(color.toString().substr(5, 2), 16);
            var brightness = (r * 299 + g * 587 + b * 114) / 1000;
            return brightness < 128;
        }
    }
}
