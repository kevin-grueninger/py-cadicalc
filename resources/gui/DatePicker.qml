// https://stackoverflow.com/questions/74775517/how-to-create-a-qml-pyside6-calender-widget
import QtQuick 2.15
import QtQuick.Controls 2.15
import QtQuick.Layouts 1.15

ColumnLayout {
    id: datePicker

    property var selectedDateObject: {
    }
    property date selectedDate: selectedDateObject ? new Date() : new Date(year = selectedDateObject.year, month = selectedDateObject.month - 1, day = selectedDateObject.day)
    property var selectedTime: selectedDate.getTime()
    property alias month: grid.month
    property alias year: grid.year
    property alias locale: grid.locale
    property int button_width: 24

    signal accepted()
    signal rejected()
    signal dateChanged(date newDate)
    signal onClicked(date clickedDate)

    spacing: 8

    // Navigation Controls (Year and Month)
    GridLayout {
        Layout.fillWidth: true
        columns: 3
        columnSpacing: 5
        rowSpacing: 5

        // Year navigation
        Button {
            Layout.alignment: Qt.AlignLeft
            Layout.preferredWidth: button_width
            text: "<"
            onClicked: {
                grid.year--;
            }

            background: Rectangle {
                color: parent.pressed ? "#e0e0e0" : "#f8f8f8"
                border.color: parent.pressed ? "#c0c0c0" : "#cccccc"
                border.width: 1
                radius: 4
            }

        }

        TextField {
            id: yearField

            Layout.alignment: Qt.AlignHCenter
            Layout.fillWidth: true
            text: grid.year
            horizontalAlignment: TextInput.AlignHCenter
            onEditingFinished: {
                grid.year = parseInt(yearField.text);
                dateChanged(new Date(grid.year, grid.month, 1));
            }

            background: Rectangle {
                color: "#f5f5f5"
                border.color: "#cccccc"
                border.width: 1
                radius: 4
            }

        }

        Button {
            Layout.alignment: Qt.AlignRight
            Layout.preferredWidth: button_width
            text: ">"
            onClicked: {
                grid.year++;
            }

            background: Rectangle {
                color: parent.pressed ? "#e0e0e0" : "#f8f8f8"
                border.color: parent.pressed ? "#c0c0c0" : "#cccccc"
                border.width: 1
                radius: 4
            }

        }

        // Month navigation
        Button {
            Layout.alignment: Qt.AlignLeft
            Layout.preferredWidth: button_width
            text: "<"
            onClicked: {
                if (grid.month <= 0) {
                    grid.month = 11;
                    grid.year--;
                } else {
                    grid.month--;
                }
            }

            background: Rectangle {
                color: parent.pressed ? "#e0e0e0" : "#f8f8f8"
                border.color: parent.pressed ? "#c0c0c0" : "#cccccc"
                border.width: 1
                radius: 4
            }

        }

        ComboBox {
            id: monthField

            Layout.alignment: Qt.AlignHCenter
            Layout.fillWidth: true
            model: translate.getMonths()
            currentIndex: grid.month
            onCurrentIndexChanged: {
                grid.month = monthField.currentIndex;
            }

            Connections {
                function onLanguageChanged() {
                    monthField.model = translate.getMonths();
                }

                target: translate
            }

            background: Rectangle {
                color: monthField.pressed ? "#e0e0e0" : "#f8f8f8"
                border.color: monthField.pressed ? "#c0c0c0" : "#cccccc"
                border.width: 1
                radius: 4
            }

        }

        Button {
            Layout.alignment: Qt.AlignRight
            Layout.preferredWidth: button_width
            text: ">"
            onClicked: {
                if (grid.month >= 11) {
                    grid.month = 0;
                    grid.year++;
                } else {
                    grid.month++;
                }
            }

            background: Rectangle {
                color: parent.pressed ? "#e0e0e0" : "#f8f8f8"
                border.color: parent.pressed ? "#c0c0c0" : "#cccccc"
                border.width: 1
                radius: 4
            }

        }

    }

    // Weekday header row
    Item {
        Layout.fillWidth: true
        height: 22
        Layout.bottomMargin: 2

        Row {
            anchors.fill: parent
            spacing: 0

            Repeater {
                id: weekdayRepeater
                model: translate.getWeekdaysShort()

                Rectangle {
                    width: parent.width / 7
                    height: parent.height
                    color: "#f0f0f0"
                    border.color: "#e0e0e0"
                    border.width: 1

                    TText {
                        anchors.centerIn: parent
                        key: "k_weekday_" + (index + 1) + "_short"
                        font.bold: true
                        font.pixelSize: 10
                        width: parent.width - 4
                        elide: Text.ElideRight
                        horizontalAlignment: Text.AlignHCenter
                    }

                }

            }

        }

    }

    // Calendar grid
    MonthGrid {
        id: grid

        month: Calendar.December
        year: 2022
        locale: translate.getLocale()
        Layout.fillWidth: true
        Layout.fillHeight: true
        selectedDate: datePicker.selectedDate
        onClicked: function(date) {
            selectedTime = date.getTime();
            datePicker.dateChanged(new Date(selectedTime));
            datePicker.onClicked(date);
        }
    }

    // Language change handler
    Connections {
        target: translate

        function onLanguageChanged() {
            grid.locale = Qt.locale(translate.getLocale());
            var tempMonth = grid.month;
            grid.month = -1;
            grid.month = tempMonth;
        }
    }

}
