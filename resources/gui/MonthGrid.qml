import QtQuick 2.15
import QtQuick.Controls 2.15
import QtQuick.Layouts 2.15

Rectangle {
    id: monthGrid

    property int month: 0
    property int year: 0
    property var locale: Qt.locale("en_US")

    property var onClicked: function(date) {}

    ColumnLayout {
        anchors.fill: parent
        GridLayout {
            id: dayGrid

            Layout.fillWidth: true
            Layout.fillHeight: true
            columns: 7

            Repeater {
                model: 7

                Text {
                    Layout.fillWidth: true
                    Layout.fillHeight: true
                    horizontalAlignment: Text.AlignHCenter
                    text: {
                        var firstDayOfWeek = locale.firstDayOfWeek;
                        var dayOfWeek = (index + firstDayOfWeek) % 7;
                        var weekdayDate = new Date(2021, 0, dayOfWeek + 4); // 4th Jan 2021 is a Monday
                        return weekdayDate.toLocaleDateString(locale, "ddd");
                    }
                }

            }

            Repeater {
                model: {
                    var firstDay = new Date(year, month - 1, 1);
                    var lastDay = new Date(year, month, 0);
                    var days = lastDay.getDate();
                    var firstDayOfWeek = locale.firstDayOfWeek;
                    var dayOfWeek = firstDay.getDay() - 1;
                    return days + dayOfWeek;
                }

                Button {
                    width: 20
                    height: 20
                    text: {
                        var firstDay = new Date(year, month - 1, 1);
                        var lastDay = new Date(year, month, 0);
                        var days = lastDay.getDate();
                        var firstDayOfWeek = locale.firstDayOfWeek;
                        var dayOfWeek = firstDay.getDay() - 1;
                        var day = index - dayOfWeek + 1;
                        if (index < dayOfWeek || day > days)
                            return "";

                        return day;
                    }
                    onClicked: {
                        var firstDay = new Date(year, month - 1, 1);
                        var lastDay = new Date(year, month, 0);
                        var days = lastDay.getDate();
                        var firstDayOfWeek = locale.firstDayOfWeek;
                        var dayOfWeek = firstDay.getDay();
                        var day = index - dayOfWeek + 1;
                        if (index < dayOfWeek || day > days)
                            return ;

                        var date = new Date(year, month - 1, day);
                        console.log("Date clicked: " + date.toISOString());
                        monthGrid.onClicked(date);
                    }
                }

            }

        }

    }

}
