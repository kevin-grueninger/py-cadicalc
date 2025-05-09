import QtQuick 2.15
import QtQuick.Controls 2.15
import QtQuick.Layouts 2.15

Rectangle {
    id: dateContainer

    property alias selectedDate: datePicker.selectedDate
    property alias selectedDateObject: datePicker.selectedDateObject
    property color backgroundColor: Style.panel.backgroundColor
    property color borderColor: Style.panel.borderColor
    property int borderWidth: Style.panel.borderWidth
    property int borderRadius: Style.panel.borderRadius
    property color textColor: Style.textColor
    signal datePickerToggled(bool show)
    signal valueChanged(var value)
    
    width: parent.width
    height: parent.height
    color: backgroundColor
      ColumnLayout {
        spacing: Style.smallMargin
        anchors.fill: parent
        anchors.margins: Style.smallMargin
        
        Rectangle {
            color: backgroundColor
            border.color: borderColor
            border.width: borderWidth
            radius: borderRadius
            Layout.fillWidth: true
            Layout.fillHeight: true
            
            Button {
                id: dateButton
                
                anchors.fill: parent
                anchors.margins: Style.smallMargin
                text: selectedDate ? selectedDate.toLocaleDateString(translate.getLocale()) : translate.tr("k_select_date")
                font.family: Style.fontFamily
                font.pixelSize: Style.fontSizeDefault
                
                contentItem: Text {
                    text: dateButton.text
                    font: dateButton.font
                    color: Style.button.textColor
                    horizontalAlignment: Text.AlignHCenter
                    verticalAlignment: Text.AlignVCenter
                    elide: Text.ElideRight
                }
                
                // Fix binding loop by using a custom background with fixed properties
                background: Rectangle {
                    color: {
                        if (!dateButton.enabled) {
                            return Style.button.backgroundColorDisabled;
                        } else if (dateButton.pressed) {
                            return Style.button.backgroundColorPressed;
                        } else if (dateButton.hovered) {
                            return Style.button.backgroundColorHover;
                        } else {
                            return Style.button.backgroundColor;
                        }
                    }
                    border.color: {
                        if (!dateButton.enabled) {
                            return Style.button.borderColorDisabled;
                        } else if (dateButton.pressed) {
                            return Style.button.borderColorPressed || Style.button.borderColor;
                        } else if (dateButton.hovered) {
                            return Style.button.borderColorHover || Style.button.borderColor;
                        } else {
                            return Style.button.borderColor;
                        }
                    }
                    border.width: Style.button.borderWidth
                    radius: Style.button.borderRadius
                    anchors.fill: parent
                }
                  onClicked: {
                    datePickerPopup.open();
                    datePickerToggled(true);
                }
                
                Popup {
                    id: datePickerPopup
                    
                    width: 280
                    height: 320
                    x: 0
                    y: dateContainer.height
                    modal: true
                    focus: true
                    padding: Style.defaultPadding
                    closePolicy: Popup.CloseOnEscape | Popup.CloseOnPressOutside
                    
                    onOpened: {
                        datePickerToggled(true);
                    }
                    onClosed: {
                        datePickerToggled(false);
                    }
                    
                    contentItem: Item {
                        anchors.fill: parent
                        
                        Rectangle {
                            anchors.fill: parent
                            color: Style.backgroundColor
                            border.color: Style.borderColor
                            border.width: Style.borderWidth
                            radius: Style.borderRadius
                            
                            ColumnLayout {
                                anchors.fill: parent
                                anchors.margins: Style.smallPadding
                                spacing: Style.smallMargin
                                
                                // Header with title and close button
                                Rectangle {
                                    Layout.fillWidth: true
                                    height: 30
                                    color: "transparent"
                                    
                                    Text {
                                        anchors.left: parent.left
                                        anchors.verticalCenter: parent.verticalCenter
                                        text: translate.tr("k_select_date")
                                        font.family: Style.fontFamily
                                        font.pixelSize: Style.fontSizeMedium
                                        font.bold: true
                                        color: Style.textColor
                                    }
                                    
                                    Button {
                                        id: closeButton
                                        anchors.right: parent.right
                                        anchors.verticalCenter: parent.verticalCenter
                                        width: 30
                                        height: 30
                                        text: "✕"
                                        font.family: Style.fontFamily
                                        font.pixelSize: Style.fontSizeDefault
                                        
                                        contentItem: Text {
                                            text: closeButton.text
                                            font: closeButton.font
                                            color: Style.button.textColor
                                            horizontalAlignment: Text.AlignHCenter
                                            verticalAlignment: Text.AlignVCenter
                                        }
                                        
                                        background: Rectangle {
                                            color: {
                                                if (!closeButton.enabled) {
                                                    return Style.button.backgroundColorDisabled;
                                                } else if (closeButton.pressed) {
                                                    return Style.button.backgroundColorPressed;
                                                } else if (closeButton.hovered) {
                                                    return Style.button.backgroundColorHover;
                                                } else {
                                                    return Style.button.backgroundColor;
                                                }
                                            }
                                            border.color: {
                                                if (!closeButton.enabled) {
                                                    return Style.button.borderColorDisabled;
                                                } else if (closeButton.pressed) {
                                                    return Style.button.borderColorPressed || Style.button.borderColor;
                                                } else if (closeButton.hovered) {
                                                    return Style.button.borderColorHover || Style.button.borderColor;
                                                } else {
                                                    return Style.button.borderColor;
                                                }
                                            }
                                            border.width: Style.button.borderWidth
                                            radius: Style.button.borderRadius
                                        }
                                        
                                        onClicked: {
                                            datePickerPopup.close();
                                        }
                                    }
                                }
                                
                                // DatePicker component with full height and width
                                DatePicker {
                                    id: datePicker
                                    Layout.fillWidth: true
                                    Layout.fillHeight: true
                                    selectedDateObject: valueLoader.value.value
                                    selectedDate: valueLoader.value.value ? new Date(valueLoader.value.value.year, valueLoader.value.value.month - 1, valueLoader.value.value.day) : new Date()
                                    onDateChanged: {
                                        datePickerPopup.close();
                                    }
                                }
                            }
                        }
                    }
                }
            }
        }
    }
}
