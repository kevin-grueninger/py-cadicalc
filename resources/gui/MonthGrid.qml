import QtQuick 2.15
import QtQuick.Controls 2.15
import QtQuick.Layouts 2.15

Rectangle {
    id: monthGrid

    property int month: 0
    property int year: 0
    property var locale: Qt.locale(translate.getLocale())
    property date selectedDate: new Date()

    // Signal to handle date selection
    signal clicked(var date)

    color: "transparent"
    // Update the grid when locale changes
    onLocaleChanged: {
        // Force refresh the grid to adjust for new first day of week
        var tempMonth = month;
        month = -1;
        month = tempMonth;
    }

    ColumnLayout {
        anchors.fill: parent
        spacing: 0

        GridLayout {
            id: dayGrid

            Layout.fillWidth: true
            Layout.fillHeight: true
            columns: 7
            rowSpacing: 2
            columnSpacing: 2

            // Date grid cells
            Repeater {
                // Fixed 6 rows of 7 days to avoid grid size changing

                model: {
                    var firstDay = new Date(year, month, 1);
                    var lastDay = new Date(year, month + 1, 0);
                    var days = lastDay.getDate();
                    var firstDayOfWeek = locale.firstDayOfWeek;
                    var dayOfWeek = firstDay.getDay();
                    // Adjust day of week based on firstDayOfWeek
                    if (firstDayOfWeek > 0)
                        dayOfWeek = (dayOfWeek + 7 - firstDayOfWeek) % 7;

                    // Total grid cells: days in month + leading empty cells
                    return 42;
                }

                Rectangle {
                    // Calculate the day to display
                    property int dayNumber: {
                        var firstDay = new Date(year, month, 1);
                        var dayOfWeek = firstDay.getDay();
                        // Adjust day of week based on firstDayOfWeek
                        if (locale.firstDayOfWeek > 0)
                            dayOfWeek = (dayOfWeek + 7 - locale.firstDayOfWeek) % 7;

                        return index - dayOfWeek + 1;
                    }
                    // Check if this cell is within the current month
                    property bool isCurrentMonth: {
                        return dayNumber > 0 && dayNumber <= new Date(year, month + 1, 0).getDate();
                    }
                    // Check if this cell is today
                    property bool isToday: {
                        if (!isCurrentMonth)
                            return false;

                        var today = new Date();
                        return dayNumber === today.getDate() && month === today.getMonth() && year === today.getFullYear();
                    }
                    // Check if this cell is the selected date
                    property bool isSelected: {
                        if (!isCurrentMonth)
                            return false;

                        return dayNumber === selectedDate.getDate() && month === selectedDate.getMonth() && year === selectedDate.getFullYear();
                    }

                    Layout.fillWidth: true
                    Layout.fillHeight: true
                    Layout.preferredWidth: dayGrid.width / 7
                    Layout.preferredHeight: dayGrid.height / 6
                    // Apply styling based on cell state
                    color: {
                        if (!isCurrentMonth)
                            return "#f5f5f5";

                        if (isSelected)
                            return "#d9ecff";

                        if (isToday)
                            return "#e6f7ff";

                        return "white";
                    }
                    border.color: "#e0e0e0"
                    border.width: 1

                    // Cell content
                    Text {
                        anchors.centerIn: parent
                        text: parent.isCurrentMonth ? parent.dayNumber : ""
                        opacity: parent.isCurrentMonth ? 1 : 0.3
                        color: parent.isSelected ? "#0078d7" : parent.isToday ? "#0078d7" : "#333333"
                        font.bold: parent.isToday || parent.isSelected
                    }

                    // Click handler
                    MouseArea {
                        anchors.fill: parent
                        enabled: parent.isCurrentMonth
                        onClicked: {
                            if (parent.isCurrentMonth) {
                                var date = new Date(year, month, parent.dayNumber);
                                monthGrid.clicked(date);
                            }
                        }
                    }

                }

            }

        }

    }

}
