import QtQuick 2.15
import QtQuick.Controls 2.15
import ".." as Gui

// StyleLoader is responsible for loading style definitions from styles.toml
// and applying them to the Style singleton
QtObject {
    id: styleLoader
    
    // Signal emitted when styles are loaded or changed
    signal stylesLoaded()
    
    // Reference to the style bridge
    property var styleBridge: null
    
    // Load styles from TOML file via bridge
    function loadStyles() {
        if (!styleBridge) {
            console.error("StyleLoader: styleBridge not set, cannot load styles")
            return false
        }
        
        // Load styles from the TOML file
        var success = styleBridge.load_styles()
        if (success) {
            applyStyles()
            stylesLoaded()
            return true
        } else {
            console.error("StyleLoader: Failed to load styles")
            return false
        }
    }
    
    // Apply loaded styles to the Style singleton
    function applyStyles() {
        if (!styleBridge) {
            console.error("StyleLoader: styleBridge not set, cannot apply styles")
            return false
        }
        
        try {
            // Apply theme
            Style.currentTheme = styleBridge.get_current_theme()
            
            // Apply global styles
            applyColorStyles()
            applyDimensionStyles()
            applyTypographyStyles()
            
            // Apply component-specific styles
            applyComponentStyles()
            
            console.log("StyleLoader: Applied styles successfully")
            return true
        } catch (error) {
            console.error("StyleLoader: Error applying styles:", error)
            return false
        }
    }
    
    // Apply color styles
    function applyColorStyles() {
        // Main colors
        Style.backgroundColor = styleBridge.get_color("backgroundColor")
        Style.primaryColor = styleBridge.get_color("primaryColor")
        Style.accentColor = styleBridge.get_color("accentColor")
        Style.secondaryColor = styleBridge.get_color("secondaryColor")
        
        // Background colors
        Style.panelBackgroundColor = styleBridge.get_color("panelBackgroundColor")
        Style.fieldBackgroundColor = styleBridge.get_color("fieldBackgroundColor")
        Style.fieldBackgroundPressedColor = styleBridge.get_color("fieldBackgroundPressedColor")
        
        // Border colors
        Style.borderColor = styleBridge.get_color("borderColor")
        Style.borderColorPressed = styleBridge.get_color("borderColorPressed")
        Style.borderColorFocus = styleBridge.get_color("borderColorFocus")
        Style.borderColorError = styleBridge.get_color("borderColorError")
        
        // Text colors
        Style.textColor = styleBridge.get_color("textColor")
        Style.textColorDimmed = styleBridge.get_color("textColorDimmed")
        Style.textColorError = styleBridge.get_color("textColorError")
        Style.textColorDisabled = styleBridge.get_color("textColorDisabled")
        Style.linkColor = styleBridge.get_color("linkColor")
        
        // Other colors
        Style.iconColor = styleBridge.get_color("iconColor") 
        Style.separatorColor = styleBridge.get_color("separatorColor")
        Style.highlightColor = styleBridge.get_color("highlightColor")
        Style.shadowColor = styleBridge.get_color("shadowColor")    }
    
    // Apply dimension styles
    function applyDimensionStyles() {
        // Border properties
        Style.borderWidth = styleBridge.get_dimension("borderWidth")
        Style.borderRadius = styleBridge.get_dimension("borderRadius")
        
        // Margins and paddings
        Style.smallMargin = styleBridge.get_dimension("smallMargin")
        Style.defaultMargin = styleBridge.get_dimension("defaultMargin")
        Style.largeMargin = styleBridge.get_dimension("largeMargin")
        
        Style.smallPadding = styleBridge.get_dimension("smallPadding")
        Style.defaultPadding = styleBridge.get_dimension("defaultPadding")
        Style.largePadding = styleBridge.get_dimension("largePadding")
        
        // Component dimensions
        Style.defaultComponentHeight = styleBridge.get_dimension("defaultComponentHeight")
        Style.buttonHeight = styleBridge.get_dimension("buttonHeight")
        Style.inputFieldHeight = styleBridge.get_dimension("inputFieldHeight")
        Style.iconSize = styleBridge.get_dimension("iconSize")
        Style.largeIconSize = styleBridge.get_dimension("largeIconSize")
        Style.checkboxSize = styleBridge.get_dimension("checkboxSize")
        Style.radioButtonSize = styleBridge.get_dimension("radioButtonSize")
        Style.sliderHeight = styleBridge.get_dimension("sliderHeight")
        Style.progressBarHeight = styleBridge.get_dimension("progressBarHeight")
        Style.dividerHeight = styleBridge.get_dimension("dividerHeight")
        Style.cardElevation = styleBridge.get_dimension("cardElevation")
        Style.focusOutlineWidth = styleBridge.get_dimension("focusOutlineWidth")
    }
    
    // Apply typography styles
    function applyTypographyStyles() {
        Style.fontFamily = styleBridge.get_component_property("typography", "fontFamily")
        
        Style.fontSizeSmall = styleBridge.get_dimension("fontSizeSmall")
        Style.fontSizeDefault = styleBridge.get_dimension("fontSizeDefault")
        Style.fontSizeMedium = styleBridge.get_dimension("fontSizeMedium")
        Style.fontSizeLarge = styleBridge.get_dimension("fontSizeLarge")
        Style.fontSizeHeader = styleBridge.get_dimension("fontSizeHeader")
        Style.fontSizeTitle = styleBridge.get_dimension("fontSizeTitle")
        
        Style.lineHeightSmall = styleBridge.get_dimension("lineHeightSmall")
        Style.lineHeightDefault = styleBridge.get_dimension("lineHeightDefault")
        Style.lineHeightMedium = styleBridge.get_dimension("lineHeightMedium")
        Style.lineHeightLarge = styleBridge.get_dimension("lineHeightLarge")
        Style.lineHeightHeader = styleBridge.get_dimension("lineHeightHeader")
        Style.lineHeightTitle = styleBridge.get_dimension("lineHeightTitle")
    }
    
    // Apply component-specific styles
    function applyComponentStyles() {
        // Button
        applyComponentStyle("button", Style.button)
        applyComponentStyle("primaryButton", Style.primaryButton)
        applyComponentStyle("textField", Style.textField)
        applyComponentStyle("checkbox", Style.checkbox)
        applyComponentStyle("radioButton", Style.radioButton)
        applyComponentStyle("comboBox", Style.comboBox)
        applyComponentStyle("panel", Style.panel)
        applyComponentStyle("card", Style.card)
        applyComponentStyle("label", Style.label)
        applyComponentStyle("labelBold", Style.labelBold)
        applyComponentStyle("separator", Style.separator)
        applyComponentStyle("table", Style.table)
        applyComponentStyle("tab", Style.tab)
        applyComponentStyle("dialog", Style.dialog)
        applyComponentStyle("progressBar", Style.progressBar)
        applyComponentStyle("slider", Style.slider)
        applyComponentStyle("switchStyle", Style.switchStyle)
        applyComponentStyle("menu", Style.menu)
        applyComponentStyle("tooltip", Style.tooltip)
    }
    
    // Helper function to apply properties to a component style object
    function applyComponentStyle(componentName, styleObject) {
        // Get all properties from style bridge for this component
        var props = styleBridge.get_component_properties(componentName)
        if (!props) return
        
        // Apply each property to the style object
        for (var i = 0; i < props.length; i++) {
            var propName = props[i]
            var propValue = styleBridge.get_component_property(componentName, propName)
            
            // Handle color properties
            if (propName.indexOf("color") >= 0 || propName.indexOf("Color") >= 0) {
                styleObject[propName] = propValue
            } 
            // Handle numeric properties
            else if (!isNaN(parseInt(propValue))) {
                styleObject[propName] = parseInt(propValue)
            }
            // Other properties (strings, etc.)
            else {
                styleObject[propName] = propValue
            }
        }
    }
    
    // Set the current theme
    function setTheme(themeName) {
        if (!styleBridge) {
            console.error("StyleLoader: styleBridge not set, cannot set theme")
            return false
        }
        
        var success = styleBridge.set_theme(themeName)
        if (success) {
            applyStyles()
            stylesLoaded()
            return true
        } else {
            console.error("StyleLoader: Failed to set theme to " + themeName)
            return false
        }
    }
    
    // Reset to default styles
    function resetStyles() {
        return setTheme("light")
    }
    
    // Load styles when component is completed
    Component.onCompleted: {
        loadStyles()
    }
}
