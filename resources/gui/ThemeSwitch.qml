// ThemeSwitch.qml - A component to switch between light and dark themes
import QtQuick 2.15
import QtQuick.Controls 2.15
import QtQuick.Layouts 1.15
import "." as Gui
import "./Style"

Item {
    id: themeSwitch
    width: switchLayout.width
    height: switchLayout.height
    
    property string currentTheme: Style.currentTheme
    
    // Signal emitted when theme is changed
    signal themeChanged(string themeName)
    
    // Reference to StyleLoader
    property var styleLoader: null
    
    RowLayout {
        id: switchLayout
        spacing: Style.defaultMargin
        
        // Light theme icon
        Rectangle {
            width: 24
            height: 24
            radius: 12
            color: "transparent"
            
            Image {
                anchors.centerIn: parent
                width: 20
                height: 20
                source: "../images/light_mode.svg"
                opacity: currentTheme === "light" ? 1.0 : 0.6
            }
        }
        
        // Switch control
        Switch {
            id: themeToggle
            checked: currentTheme === "dark"
            
            indicator: Rectangle {
                implicitWidth: Style.switchStyle.trackWidth
                implicitHeight: Style.switchStyle.trackHeight
                radius: Style.switchStyle.trackBorderRadius
                color: themeToggle.checked ? Style.switchStyle.trackOnColor : Style.switchStyle.trackOffColor
                opacity: themeToggle.enabled ? 1.0 : Style.switchStyle.disabledOpacity
                
                Rectangle {
                    x: themeToggle.checked ? parent.width - width - 2 : 2
                    y: (parent.height - height) / 2
                    width: Style.switchStyle.handleSize
                    height: Style.switchStyle.handleSize
                    radius: Style.switchStyle.handleBorderRadius
                    color: themeToggle.checked ? Style.switchStyle.handleOnColor : Style.switchStyle.handleOffColor
                    border.color: themeToggle.checked ? Style.switchStyle.trackOnColor : Style.switchStyle.trackOffColor
                    border.width: 1
                    
                    // Smooth transition animation
                    Behavior on x {
                        NumberAnimation { duration: 150 }
                    }
                }
            }
            
            onToggled: {
                var newTheme = checked ? "dark" : "light"
                
                // Use styleLoader to change theme if available
                if (styleLoader) {
                    var success = styleLoader.setTheme(newTheme)
                    if (success) {
                        themeChanged(newTheme)
                    }
                } else {
                    console.error("ThemeSwitch: styleLoader not set, cannot change theme")
                }
            }
        }
        
        // Dark theme icon
        Rectangle {
            width: 24
            height: 24
            radius: 12
            color: "transparent"
            
            Image {
                anchors.centerIn: parent
                width: 20
                height: 20
                source: "../images/dark_mode.svg"
                opacity: currentTheme === "dark" ? 1.0 : 0.6
            }
        }
    }
    
    // Update switch state when theme changes
    onCurrentThemeChanged: {
        themeToggle.checked = currentTheme === "dark"
    }
}
