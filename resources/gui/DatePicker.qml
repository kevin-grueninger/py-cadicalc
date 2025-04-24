// https://stackoverflow.com/questions/74775517/how-to-create-a-qml-pyside6-calender-widget
import QtQuick 2.15
import QtQuick.Controls 2.15
import QtQuick.Layouts 1.15

ColumnLayout {
    // DayOfWeekRow {
    //     locale: grid.locale
    //     Layout.fillWidth: true
    // }

    id: datePicker

    property var selectedDateObject: {
    }
    property date selectedDate: selectedDateObject ? new Date() : new Date(year = selectedDateObject.year, month = selectedDateObject.month - 1, day = selectedDateObject.day)
    property var selectedTime: selectedDate.getTime()
    property alias month: grid.month
    property alias year: grid.year
    property alias locale: grid.locale
    property int button_width: 20

    signal accepted()
    signal rejected()
    signal dateChanged(date newDate)
    signal onClicked(date clickedDate) // Add this signal

    Component.onCompleted: {
    }

    GridLayout {
        Layout.fillWidth: true
        columns: 3
        columnSpacing: 5

        Button {
            Layout.alignment: Qt.AlignLeft
            Layout.preferredWidth: button_width
            text: "<"
            onClicked: {
                grid.year--;
            }
        }

        TextField {
            id: yearField

            Layout.alignment: Qt.AlignHCenter
            Layout.fillWidth: true
            text: grid.year
            onEditingFinished: {
                grid.year = parseInt(yearField.text);
            }
        }

        Button {
            Layout.alignment: Qt.AlignLeft
            Layout.preferredWidth: button_width
            text: ">"
            onClicked: {
                grid.year++;
            }
        }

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
                target: translate
                function onLanguageChanged() {
                    monthField.model = translate.getMonths();
                }
            }

        }

        Button {
            Layout.alignment: Qt.AlignLeft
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
        }

    }

    MonthGrid {
        // delegate: Text {
        //     property MonthGrid control: grid
        //     property bool isCurrentItem: model.date.getTime() === selectedTime
        //     horizontalAlignment: Text.AlignHCenter
        //     verticalAlignment: Text.AlignVCenter
        //     opacity: model.month === control.month ? 1 : 0.5
        //     text: day
        //     font: control.font
        //     Rectangle {
        //         anchors.fill: parent
        //         anchors.margins: -4
        //         radius: 4
        //         visible: isCurrentItem
        //         color: "#fcc"
        //         z: -2
        //     }
        // }

        id: grid

        month: Calendar.December
        year: 2022
        locale: translate.getLocale()
        Layout.fillWidth: true
        onClicked: function(date) {
            selectedTime = date.getTime();
            datePicker.dateChanged(new Date(selectedTime));
            datePicker.onClicked(date);
        }
    }

}
