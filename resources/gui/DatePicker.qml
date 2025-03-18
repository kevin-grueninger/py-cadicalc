// https://stackoverflow.com/questions/74775517/how-to-create-a-qml-pyside6-calender-widget
import QtQuick 2.15
import QtQuick.Controls 2.15
import QtQuick.Layouts 2.15

Rectangle {

    property var selectedDate: new Date()


    ColumnLayout {
        id: columnLayout
        anchors.fill: parent

        GridLayout {
            id: buttonGrid
            anchors.left: parent.left
            anchors.right: parent.right
            anchors.leftMargin: 0
            anchors.rightMargin: 0
            Layout.alignment: Qt.AlignLeft | Qt.AlignTop
            rows: 2
            Layout.fillHeight: false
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
                Layout.fillHeight: false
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
                model: [qsTr("January"), qsTr("February"), qsTr("March"), qsTr("April"), qsTr("May"), qsTr("June"), qsTr("July"), qsTr("August"), qsTr("September"), qsTr("October"), qsTr("November"), qsTr("December")]
                currentIndex: grid.month
                onCurrentIndexChanged: {
                    grid.month = monthField.currentIndex;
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
            Layout.fillWidth: true
            z: 1
            Layout.fillHeight: true
            month: Calendar.December
            year: 2022
            locale: Qt.locale("de_DE")
            onClicked: function(date) {
                selectedTime = date.getTime();
                datePicker.dateChanged(new Date(selectedTime));
                datePicker.onClicked(date); // Emit the onClicked signal
            }
        }
    }
}
