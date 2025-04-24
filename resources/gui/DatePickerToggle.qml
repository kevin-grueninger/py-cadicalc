import QtQuick 2.15
import QtQuick.Controls 2.15
import QtQuick.Layouts 2.15

Rectangle {
    id: dateContainer

    property bool showDatePicker: false
    property alias selectedDate: datePicker.selectedDate
    property alias selectedDateObject: datePicker.selectedDateObject

    signal datePickerToggled(bool show)

    Layout.fillWidth: true
    Layout.fillHeight: true

    width: parent.width
    height: parent.height
    

    Button {
        id: dateButton

        anchors.fill: parent
        text: selectedDate ? selectedDate.toLocaleDateString(translate.getLocale()) : translate.tr("k_select_date")
        onClicked: {
            datePickerPopup.open();
            datePickerToggled(true);
        }

        Popup {
            id: datePickerPopup

            width: 250
            height: 250
            x: 0
            y: dateContainer.height
            modal: true
            focus: true
            closePolicy: Popup.CloseOnEscape | Popup.CloseOnPressOutside
            onOpened: {
                datePickerToggled(true);
            }
            onClosed: {
                datePickerToggled(false);
            }

            contentItem: Rectangle {
                width: implicitWidth
                height: implicitHeight
                color: "white"
                border.color: "black"
                border.width: 1

                DatePicker {
                    id: datePicker

                    // anchors.fill: parent
                    anchors.margins: 10
                    selectedDateObject: valueLoader.value.value
                    selectedDate: valueLoader.value.value ? new Date(valueLoader.value.value.year, valueLoader.value.value.month - 1, valueLoader.value.value.day) : new Date()
                    onDateChanged: {
                        datePickerPopup.close();
                    }
                }

                Button {
                    id: closeButton

                    anchors.top: parent.top
                    anchors.right: parent.right
                    anchors.rightMargin: 10
                    width: implicitWidth
                    onClicked: {
                        datePickerPopup.close();
                    }

                    TText {
                        anchors.fill: parent
                        key: "k_close"
                    }

                }

            }

        }

    }

}
