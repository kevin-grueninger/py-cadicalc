import QtQuick 2.15
import QtQuick.Controls 2.15
import QtQuick.Layouts 2.15
import "." as Gui

Rectangle {
    id: booleanWrapper

    property bool booleanValue: false
    property bool storedValue: false

    signal valueChanged(bool value)

    color: "transparent"
    
    Component.onCompleted: {
        // Initialize with booleanValue if provided from parent
        storedValue = booleanValue;
        booleanComboBox.currentIndex = storedValue ? 0 : 1;
    }

    ColumnLayout {
        spacing: Style.smallMargin
        anchors.fill: parent
        anchors.margins: Style.smallMargin

        Rectangle {
            color: Style.panelBackgroundColor
            border.color: Style.borderColor
            border.width: Style.borderWidth
            radius: Style.borderRadius
            Layout.fillWidth: true
            ComboBox {
                id: booleanComboBox

                anchors.fill: parent
                anchors.margins: Style.smallMargin
                model: [translate.tr("k_yes"), translate.tr("k_no")]
                font.family: Style.fontFamily
                font.pixelSize: Style.fontSizeDefault
                
                // Style customization
                contentItem: Text {
                    leftPadding: Style.smallPadding
                    text: booleanComboBox.displayText
                    font: booleanComboBox.font
                    color: Style.comboBox.textColor
                    verticalAlignment: Text.AlignVCenter
                    elide: Text.ElideRight
                }
                
                indicator: Canvas {
                    id: canvas
                    x: booleanComboBox.width - width - Style.smallPadding
                    y: booleanComboBox.height / 2 - height / 2
                    width: 12
                    height: 8
                    contextType: "2d"

                    Connections {
                        target: booleanComboBox
                        function onPressedChanged() { canvas.requestPaint(); }
                    }

                    onPaint: {
                        context.reset();
                        context.moveTo(0, 0);
                        context.lineTo(width, 0);
                        context.lineTo(width / 2, height);
                        context.closePath();
                        context.fillStyle = booleanComboBox.enabled 
                            ? Style.comboBox.arrowColor
                            : Style.comboBox.arrowColorDisabled;
                        context.fill();
                    }
                }

                // Fix binding loop by using a custom background with fixed properties
                background: Rectangle {
                    color: {
                        if (!booleanComboBox.enabled) {
                            return Style.comboBox.backgroundColorDisabled;
                        } else if (booleanComboBox.pressed) {
                            return Style.comboBox.backgroundColorPressed;
                        } else {
                            return Style.comboBox.backgroundColor;
                        }
                    }
                    border.color: {
                        if (!booleanComboBox.enabled) {
                            return Style.comboBox.borderColorDisabled;
                        } else if (booleanComboBox.pressed) {
                            return Style.comboBox.borderColorFocus;
                        } else if (booleanComboBox.hovered) {
                            return Style.comboBox.borderColorHover;
                        } else {
                            return Style.comboBox.borderColor;
                        }
                    }
                    border.width: Style.comboBox.borderWidth
                    radius: Style.comboBox.borderRadius
                    // Don't bind to combobox width/height to avoid binding loop
                    anchors.fill: parent
                }
                
                // Style the popup
                popup: Popup {
                    y: booleanComboBox.height
                    width: booleanComboBox.width
                    implicitHeight: contentItem.implicitHeight
                    padding: 1

                    contentItem: ListView {
                        clip: true
                        implicitHeight: contentHeight
                        model: booleanComboBox.popup.visible ? booleanComboBox.delegateModel : null
                        currentIndex: booleanComboBox.highlightedIndex

                        ScrollIndicator.vertical: ScrollIndicator { }
                    }

                    background: Rectangle {
                        color: Style.backgroundColor
                        border.color: Style.borderColor
                        border.width: Style.borderWidth
                        radius: Style.borderRadius
                    }
                }

                onCurrentIndexChanged: {
                    booleanValue = (currentIndex === 0);
                    storedValue = booleanValue;
                    valueChanged(booleanValue);
                }
            }
        }
    }

    Connections {
        function onLanguageChanged() {
            var previousValue = storedValue;
            booleanComboBox.model = [translate.tr("k_yes"), translate.tr("k_no")];
            booleanComboBox.currentIndex = previousValue ? 0 : 1;
        }

        target: translate
    }
}
