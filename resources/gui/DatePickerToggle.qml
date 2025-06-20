import Gui 1.0
import QtQuick 2.15
import QtQuick.Controls 2.15
import QtQuick.Layouts 2.15

ContentRect {
    id: dateContainer

    property date selectedDate: new Date()
    property var selectedDateObject: ({
    })
    property color backgroundColor: Style.panel.backgroundColor
    property color borderColor: Style.panel.borderColor
    // Internal flag to prevent binding loops
    property bool _updatingInternally: false

    signal datePickerToggled(bool show)
    signal valueChanged(var value)

    // Helper function to update selectedDateObject from selectedDate
    function updateSelectedDateObjectFromDate() {
        if (_updatingInternally)
            return ;

        _updatingInternally = true;
        selectedDateObject = {
            "qt_type": "date",
            "year": selectedDate.getFullYear(),
            "month": selectedDate.getMonth() + 1,
            "day": selectedDate.getDate()
        };
        _updatingInternally = false;
    }

    // Update selectedDate when selectedDateObject changes from external sources
    function updateSelectedDateFromObject(dateObj) {
        if (_updatingInternally)
            return ;

        if (dateObj && dateObj.year && dateObj.month && dateObj.day) {
            _updatingInternally = true;
            var newDate = new Date(dateObj.year, dateObj.month - 1, dateObj.day);
            // Only update if the date is actually different to avoid loops
            if (selectedDate.getTime() !== newDate.getTime())
                selectedDate = newDate;

            _updatingInternally = false;
        }
    }

    fillParentWidth: false
    // Initialize selectedDateObject from selectedDate on component startup
    Component.onCompleted: {
        updateSelectedDateObjectFromDate();
    }
    // When selectedDate changes, update selectedDateObject
    onSelectedDateChanged: {
        if (!_updatingInternally) {
            updateSelectedDateObjectFromDate();
            valueChanged(selectedDateObject);
        }
    }
    // When selectedDateObject changes externally, update selectedDate
    onSelectedDateObjectChanged: {
        if (!_updatingInternally)
            updateSelectedDateFromObject(selectedDateObject);

    }

    CButton {
        id: dateButton

        anchors.left: parent.left
        anchors.right: parent.right
        anchors.top: parent.top
        text: selectedDate ? selectedDate.toLocaleDateString(translate.getLocale()) : translate.tr("k_select_date")
        font.family: Style.fontFamily
        font.pixelSize: Style.fontSizeDefault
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
                                onClicked: {
                                    datePickerPopup.close();
                                }

                                contentItem: Text {
                                    text: closeButton.text
                                    font: closeButton.font
                                    color: Style.button.textColor
                                    horizontalAlignment: Text.AlignHCenter
                                    verticalAlignment: Text.AlignVCenter
                                }

                                background: Rectangle {
                                    color: {
                                        if (!closeButton.enabled)
                                            return Style.button.backgroundColorDisabled;
                                        else if (closeButton.pressed)
                                            return Style.button.backgroundColorPressed;
                                        else if (closeButton.hovered)
                                            return Style.button.backgroundColorHover;
                                        else
                                            return Style.button.backgroundColor;
                                    }
                                    border.color: {
                                        if (!closeButton.enabled)
                                            return Style.button.borderColorDisabled;
                                        else if (closeButton.pressed)
                                            return Style.button.borderColorPressed || Style.button.borderColor;
                                        else if (closeButton.hovered)
                                            return Style.button.borderColorHover || Style.button.borderColor;
                                        else
                                            return Style.button.borderColor;
                                    }
                                    border.width: Style.button.borderWidth
                                    radius: Style.button.borderRadius
                                }

                            }

                        }

                        // DatePicker component with full height and width
                        DatePicker {
                            id: datePicker

                            Layout.fillWidth: true
                            Layout.fillHeight: true
                            selectedDateObject: dateContainer.selectedDateObject
                            selectedDate: dateContainer.selectedDate
                            onDateChanged: function(newDate) {
                                dateContainer.selectedDate = newDate;
                                dateContainer.selectedDateObject = {
                                    "qt_type": "date",
                                    "year": newDate.getFullYear(),
                                    "month": newDate.getMonth() + 1,
                                    "day": newDate.getDate()
                                };
                                dateContainer.valueChanged(dateContainer.selectedDateObject);
                                datePickerPopup.close();
                            }
                        }

                    }

                }

            }

        }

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
                if (!dateButton.enabled)
                    return Style.button.backgroundColorDisabled;
                else if (dateButton.pressed)
                    return Style.button.backgroundColorPressed;
                else if (dateButton.hovered)
                    return Style.button.backgroundColorHover;
                else
                    return Style.button.backgroundColor;
            }
            border.color: {
                if (!dateButton.enabled)
                    return Style.button.borderColorDisabled;
                else if (dateButton.pressed)
                    return Style.button.borderColorPressed || Style.button.borderColor;
                else if (dateButton.hovered)
                    return Style.button.borderColorHover || Style.button.borderColor;
                else
                    return Style.button.borderColor;
            }
            border.width: Style.button.borderWidth
            radius: Style.button.borderRadius
            anchors.fill: parent
        }

    }

}
