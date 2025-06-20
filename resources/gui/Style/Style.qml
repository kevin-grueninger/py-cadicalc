// Singleton type that provides application styling
pragma Singleton
import QtQuick 2.15

QtObject {
    id: style
    // Current theme
    property string currentTheme: "light"
    
    // Signal emitted when theme changes
    signal themeChanged()
    
    // Method to set the current theme
    function setTheme(themeName) {
        if (themeName !== currentTheme) {
            currentTheme = themeName
            themeChanged()
        }
    }
    
    // ---------------
    // Color definitions
    // ---------------
    
    // Main colors
    readonly property color backgroundColor: "#ffffff"
    readonly property color primaryColor: "#333333"      // Main application color (dark grey)
    readonly property color accentColor: "#0078d7"       // Accent color (blue)
    readonly property color secondaryColor: "#00a5a5"    // Secondary accent color
    
    // Background colors for various components
    readonly property color panelBackgroundColor: "#f5f5f5"     // Light grey for panels
    readonly property color fieldBackgroundColor: "#f8f8f8"     // Lighter grey for input fields
    readonly property color fieldBackgroundPressedColor: "#e0e0e0" // Pressed input field color
    
    // Border colors
    readonly property color borderColor: "#cccccc"           // Standard border
    readonly property color borderColorPressed: "#c0c0c0"    // Pressed state border
    readonly property color borderColorFocus: "#0078d7"      // Focus state border
    readonly property color borderColorError: "#ff0000"      // Error state border
    readonly property color borderColorDisabled: "#dddddd"   // Disabled state border
    
    // Text colors
    readonly property color textColor: "#333333"             // Primary text color
    readonly property color textColorDimmed: "#777777"       // Secondary text color
    readonly property color textColorError: "#ff0000"        // Error text
    readonly property color textColorDisabled: "#999999"     // Disabled text
    readonly property color linkColor: "#0078d7"             // Links
    
    // Other colors
    readonly property color iconColor: "#555555"             // Icon color
    readonly property color separatorColor: "#e0e0e0"        // Separator/divider color
    readonly property color highlightColor: "#e6f2ff"        // Highlight/selection color
    readonly property color shadowColor: Qt.rgba(0, 0, 0, 0.1) // Shadow color
    
    readonly property color fieldDisabledColor: "#f0f0f0" // Disabled field color
    readonly property color fieldBackgroundColorDisabled: "#f0f0f0" // Disabled background color
    readonly property color fieldBackgroundColorPressed: "#e0e0e0" // Pressed background color
    
    // ---------------
    // Dimensions and sizes
    // ---------------
    
    // Border properties
    readonly property int borderWidth: 1
    readonly property int borderRadius: 4
    
    // Standard margins and paddings
    readonly property int smallMargin: 4
    readonly property int defaultMargin: 8
    readonly property int largeMargin: 16
    
    readonly property int smallPadding: 4
    readonly property int defaultPadding: 8
    readonly property int largePadding: 16
    
    // Component dimensions
    readonly property int minRowWidth: 100
    readonly property int defaultComponentHeight: 50
    readonly property int smallButtonHeight: 20
    readonly property int buttonHeight: 40
    readonly property int inputFieldHeight: 30
    readonly property int iconSize: 16
    readonly property int largeIconSize: 24
    readonly property int checkboxSize: 18
    readonly property int radioButtonSize: 18
    readonly property int sliderHeight: 6
    readonly property int progressBarHeight: 8
    readonly property int dividerHeight: 1
    readonly property int cardElevation: 2
    readonly property int focusOutlineWidth: 2
    
    // Child Dimension Bounds
    readonly property int minChildWidth: 100
    readonly property int minChildHeight: 30
    readonly property int maxChildWidth: 800
    readonly property int maxChildHeight: 600


    // ---------------
    // Typography
    // ---------------
    readonly property string fontFamily: "Arial"
    
    readonly property int fontSizeSmall: 10
    readonly property int fontSizeDefault: 12
    readonly property int fontSizeMedium: 14
    readonly property int fontSizeLarge: 16
    readonly property int fontSizeHeader: 20
    readonly property int fontSizeTitle: 24
    
    readonly property int lineHeightSmall: 14
    readonly property int lineHeightDefault: 18
    readonly property int lineHeightMedium: 20
    readonly property int lineHeightLarge: 24
    readonly property int lineHeightHeader: 28
    readonly property int lineHeightTitle: 32
    
    readonly property var fontBold: Font.Bold
    readonly property var fontNormal: Font.Normal
    
    // ---------------
    // Component-specific styles
    // ---------------
    
    // Button style
    readonly property QtObject button: QtObject {
        readonly property color backgroundColor: style.panelBackgroundColor
        readonly property color backgroundColorHover: "#ededed"
        readonly property color backgroundColorPressed: style.fieldBackgroundPressedColor
        readonly property color backgroundColorDisabled: "#f5f5f5"
        readonly property color textColor: style.textColor
        readonly property color textColorDisabled: style.textColorDisabled
        readonly property int borderRadius: style.borderRadius
        readonly property int borderWidth: style.borderWidth
        readonly property color borderColor: style.borderColor
        readonly property color borderColorHover: "#b8b8b8"
        readonly property color borderColorDisabled: "#dddddd"
        readonly property int padding: style.defaultPadding
        readonly property int height: style.buttonHeight
        readonly property int minWidth: 80
        readonly property var fontWeight: style.fontNormal
        readonly property color rippleColor: Qt.rgba(0, 0, 0, 0.1)
    }
    
    // Primary button style (accent color buttons)
    readonly property QtObject primaryButton: QtObject {
        readonly property color backgroundColor: style.accentColor
        readonly property color backgroundColorHover: "#006cc1"
        readonly property color backgroundColorPressed: "#005ba1"
        readonly property color backgroundColorDisabled: "#97c2e6"
        readonly property color textColor: "#ffffff"
        readonly property color textColorDisabled: "#e0e0e0"
        readonly property int borderRadius: style.borderRadius
        readonly property int borderWidth: style.borderWidth
        readonly property color borderColor: style.accentColor
        readonly property color borderColorHover: "#006cc1"
        readonly property color borderColorDisabled: "#97c2e6"
        readonly property int padding: style.defaultPadding
        readonly property int height: style.buttonHeight
        readonly property int minWidth: 80
        readonly property var fontWeight: style.fontNormal
        readonly property color rippleColor: Qt.rgba(1, 1, 1, 0.2)
    }
    
    // TextField style
    readonly property QtObject textField: QtObject {
        // Dimensions
        readonly property int height: style.inputFieldHeight

        // Background colors
        readonly property color backgroundColor: style.fieldBackgroundColor
        readonly property color backgroundColorPressed: style.fieldBackgroundPressedColor
        readonly property color backgroundColorDisabled: style.fieldBackgroundColorDisabled

        // Border properties
        readonly property int borderWidth: style.borderWidth
        readonly property color borderColor: style.borderColor
        readonly property color borderColorPressed: style.borderColorPressed
        readonly property color borderColorFocus: style.borderColorFocus
        readonly property color borderColorError: style.borderColorError
        readonly property color borderColorDisabled: style.borderColor
        readonly property int borderRadius: style.borderRadius
        // Hover state border color
        readonly property color borderColorHover: style.highlightColor

        // Text styling
        readonly property color placeholderColor: style.textColorDisabled
        readonly property color textColor: style.textColor
        readonly property color textColorDisabled: style.textColorDisabled
        readonly property color selectionColor: style.highlightColor
    }
    
    // Checkbox style
    readonly property QtObject checkbox: QtObject {
        readonly property int size: style.checkboxSize
        readonly property color backgroundColor: style.fieldBackgroundColor
        readonly property color backgroundColorDisabled: "#f0f0f0"
        readonly property color backgroundColorChecked: style.accentColor
        readonly property color backgroundColorCheckedDisabled: "#97c2e6"
        readonly property color borderColor: style.borderColor
        readonly property color borderColorHover: "#b8b8b8"
        readonly property color borderColorFocus: style.borderColorFocus
        readonly property color borderColorDisabled: "#dddddd"
        readonly property int borderWidth: style.borderWidth
        readonly property int borderRadius: 2
        readonly property color checkmarkColor: "#ffffff"
        readonly property int labelSpacing: 8
        readonly property color labelColor: style.textColor
        readonly property color labelColorDisabled: style.textColorDisabled
        readonly property color rippleColor: Qt.rgba(0, 120/255, 215/255, 0.2)
    }
    
    // Radio button style
    readonly property QtObject radioButton: QtObject {
        readonly property int size: style.radioButtonSize
        readonly property color backgroundColor: style.fieldBackgroundColor
        readonly property color backgroundColorDisabled: "#f0f0f0"
        readonly property color dotColor: style.accentColor
        readonly property color dotColorDisabled: "#97c2e6"
        readonly property color borderColor: style.borderColor
        readonly property color borderColorHover: "#b8b8b8"
        readonly property color borderColorFocus: style.borderColorFocus
        readonly property color borderColorDisabled: "#dddddd"
        readonly property int borderWidth: style.borderWidth
        readonly property int labelSpacing: 8
        readonly property color labelColor: style.textColor
        readonly property color labelColorDisabled: style.textColorDisabled
        readonly property color rippleColor: Qt.rgba(0, 120/255, 215/255, 0.2)
    }
    
    // ComboBox style
    readonly property QtObject comboBox: QtObject {
        readonly property color backgroundColor: style.fieldBackgroundColor
        readonly property color backgroundColorDisabled: "#f0f0f0"
        readonly property color backgroundColorPressed: style.fieldBackgroundPressedColor
        readonly property color textColor: style.textColor
        readonly property color textColorDisabled: style.textColorDisabled
        readonly property color borderColor: style.borderColor
        readonly property color borderColorHover: "#b8b8b8"
        readonly property color borderColorFocus: style.borderColorFocus
        readonly property color borderColorDisabled: "#dddddd"
        readonly property int borderRadius: style.borderRadius
        readonly property int borderWidth: style.borderWidth
        readonly property int height: style.inputFieldHeight
        readonly property int dropdownMaxHeight: 200
        readonly property int dropdownItemHeight: 30
        readonly property int dropdownItemPadding: 8
        readonly property color dropdownItemColorHover: style.highlightColor
        readonly property color arrowColor: style.iconColor
        readonly property color arrowColorDisabled: style.textColorDisabled
        readonly property color selectedItemColor: style.highlightColor
    }
    
    // Container rectangles (panels)
    readonly property QtObject panel: QtObject {
        readonly property color backgroundColor: style.panelBackgroundColor
        readonly property color borderColor: style.borderColor
        readonly property int borderRadius: style.borderRadius
        readonly property int borderWidth: style.borderWidth
        readonly property int padding: style.defaultPadding
        readonly property int elevation: 1
        readonly property color shadowColor: style.shadowColor
    }
    
    // Card style (similar to panel but with different defaults)
    readonly property QtObject card: QtObject {
        readonly property color backgroundColor: style.backgroundColor
        readonly property color borderColor: "#e0e0e0"
        readonly property int borderRadius: style.borderRadius
        readonly property int borderWidth: style.borderWidth
        readonly property int padding: style.largePadding
        readonly property int elevation: style.cardElevation
        readonly property color shadowColor: style.shadowColor
        readonly property color headerBackgroundColor: style.panelBackgroundColor
        readonly property color headerTextColor: style.textColor
        readonly property int headerPadding: 12
        readonly property int contentPadding: style.largePadding
    }
    
    // Label/text style
    readonly property QtObject label: QtObject {
        readonly property color textColor: style.textColor
        readonly property color textColorDisabled: style.textColorDisabled
        readonly property int fontSize: style.fontSizeDefault
        readonly property var fontWeight: style.fontNormal
        readonly property int lineHeight: style.lineHeightDefault
    }
    
    // Bold label style
    readonly property QtObject labelBold: QtObject {
        readonly property color textColor: style.textColor
        readonly property color textColorDisabled: style.textColorDisabled
        readonly property int fontSize: style.fontSizeDefault
        readonly property var fontWeight: style.fontBold
        readonly property int lineHeight: style.lineHeightDefault
    }
    
    // Separator style
    readonly property QtObject separator: QtObject {
        readonly property color color: style.separatorColor
        readonly property int height: style.dividerHeight
        readonly property int margin: style.defaultMargin
    }
    
    // Table style
    readonly property QtObject table: QtObject {
        readonly property color backgroundColor: style.backgroundColor
        readonly property color alternateRowColor: "#f9f9f9"
        readonly property color headerBackgroundColor: "#f0f0f0"
        readonly property color headerTextColor: style.textColor
        readonly property color borderColor: "#e0e0e0"
        readonly property int borderWidth: style.borderWidth
        readonly property int cellPadding: style.defaultPadding
        readonly property int rowHeight: 40
        readonly property int headerHeight: 40
        readonly property var headerFontWeight: style.fontBold
        readonly property color selectedRowColor: style.highlightColor
        readonly property color hoverRowColor: "#f5faff"
    }
    
    // Tab style
    readonly property QtObject tab: QtObject {
        readonly property color backgroundColor: style.panelBackgroundColor
        readonly property color activeBackgroundColor: style.backgroundColor
        readonly property color textColor: "#555555"
        readonly property color activeTextColor: style.accentColor
        readonly property color borderColor: style.borderColor
        readonly property color activeBorderColor: style.accentColor
        readonly property int borderWidth: style.borderWidth
        readonly property int height: 40
        readonly property int padding: 12
        readonly property int indicatorHeight: 2
        readonly property color indicatorColor: style.accentColor
    }
    
    // Dialog style
    readonly property QtObject dialog: QtObject {
        readonly property color backgroundColor: style.backgroundColor
        readonly property color borderColor: style.borderColor
        readonly property int borderRadius: style.borderRadius
        readonly property int borderWidth: style.borderWidth
        readonly property int padding: style.largePadding
        readonly property color headerBackgroundColor: style.panelBackgroundColor
        readonly property color headerTextColor: style.textColor
        readonly property int headerPadding: 12
        readonly property int contentPadding: style.largePadding
        readonly property int footerPadding: 12
        readonly property int elevation: 4
        readonly property color shadowColor: Qt.rgba(0, 0, 0, 0.2)
        readonly property color overlayColor: Qt.rgba(0, 0, 0, 0.5)
    }
    
    // Progress bar style
    readonly property QtObject progressBar: QtObject {
        readonly property color backgroundColor: "#e0e0e0"
        readonly property color progressColor: style.accentColor
        readonly property int height: style.progressBarHeight
        readonly property int borderRadius: 4
        readonly property color indeterminateColorLight: "#b3d6ff"
        readonly property color indeterminateColorDark: style.accentColor
    }
    
    // Slider style
    readonly property QtObject slider: QtObject {
        readonly property color trackColor: "#e0e0e0"
        readonly property color activeTrackColor: style.accentColor
        readonly property color handleColor: style.backgroundColor
        readonly property color handleBorderColor: style.accentColor
        readonly property int handleSize: 16
        readonly property int trackHeight: style.sliderHeight
        readonly property int borderRadius: 3
        readonly property real disabledOpacity: 0.5
        readonly property color valueIndicatorBackgroundColor: style.accentColor
        readonly property color valueIndicatorTextColor: style.backgroundColor
        readonly property int valueIndicatorBorderRadius: 2
        readonly property color tickColor: "#999999"
        readonly property color tickLabelColor: style.textColorDimmed
    }
    
    // Switch style
    readonly property QtObject switchStyle: QtObject {
        readonly property int trackWidth: 36
        readonly property int trackHeight: 20
        readonly property int handleSize: 16
        readonly property color trackOffColor: "#cccccc"
        readonly property color trackOnColor: style.accentColor
        readonly property color handleOffColor: style.backgroundColor
        readonly property color handleOnColor: style.backgroundColor
        readonly property int trackBorderRadius: 10
        readonly property int handleBorderRadius: 8
        readonly property real disabledOpacity: 0.5
    }
    
    // Menu style
    readonly property QtObject menu: QtObject {
        readonly property color backgroundColor: style.backgroundColor
        readonly property color backgroundColorHover: style.highlightColor
        readonly property color borderColor: style.borderColor
        readonly property color textColor: style.textColor
        readonly property int itemHeight: 30
        readonly property int itemPadding: style.defaultPadding
        readonly property int spacing: 2
    }
    
    // MenuBar style
    readonly property QtObject menuBar: QtObject {
        readonly property color backgroundColor: style.panelBackgroundColor
        readonly property color borderColor: style.borderColor
        readonly property int borderWidth: style.borderWidth
        readonly property color textColor: style.textColor
        readonly property int height: 36
        readonly property int itemPadding: style.defaultPadding
    }
    
    // Tooltip style
    readonly property QtObject tooltip: QtObject {
        readonly property color backgroundColor: "#333333"
        readonly property color textColor: "#ffffff"
        readonly property int borderRadius: 2
        readonly property int padding: 6
        readonly property int fontSize: style.fontSizeSmall
        readonly property int maxWidth: 200
        readonly property color shadowColor: Qt.rgba(0, 0, 0, 0.2)
    }

    // LogConsole style
    readonly property QtObject logConsole: QtObject {
        readonly property color backgroundColor: "#f5f5f5"
        readonly property color textColor: "#333333"
        readonly property color errorTextColor: "#ff0000"
        readonly property color warningTextColor: "#ff9900"
        readonly property color infoTextColor: "#0078d7"
        readonly property int fontSize: style.fontSizeDefault
        readonly property int lineHeight: style.lineHeightDefault
        readonly property int padding: style.defaultPadding
        readonly property int borderRadius: style.borderRadius
        readonly property int maxLines: 1000
        readonly property string infoIcon: "ℹ"
        readonly property string warningIcon: "⚠"
        readonly property string errorIcon: "❗"
        readonly property string debugIcon: "🐞"

    }
}
