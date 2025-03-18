import QtQuick 2.15
import QtQuick.Controls 2.15
import QtQuick.Layouts 2.15

Item {
    id: dateContainer

    property bool showDatePicker: false
    property var selectedDate: {}
    property var selectedDateObject: {}

    Rectangle {
        anchors.fill: parent
        Text {
            text: "Unimplemented"
            anchors.centerIn: parent
        }
    }

    // property bool showDatePicker: false
    // property alias selectedDate: datePicker.selectedDate
    // property alias selectedDateObject: datePicker.selectedDateObject

    // Layout.fillWidth: true

    // Button {
    //     id: dateButton

    //     Layout.fillWidth: true
    //     text: selectedDate ? selectedDate.toLocaleDateString() : translate.tr("k_select_date")
    //     visible: !dateContainer.showDatePicker
    //     onClicked: {
    //         dateContainer.showDatePicker = true;
    //         tableRow.height = 200;
    //     }
    //     Component.onCompleted: {
    //         tableRow.height = 50;
    //     }
    // }

    // DatePicker {
    //     id: datePicker

    //     Layout.fillWidth: true
    //     Layout.fillHeight: true
    //     selectedDateObject: valueLoader.value.value
    //     selectedDate: valueLoader.value.value ? new Date(valueLoader.value.value.year, valueLoader.value.value.month - 1, valueLoader.value.value.day) : new Date()
    //     visible: dateContainer.showDatePicker
    //     Component.onCompleted: {
    //         tableRow.height = 200;
    //     }
    // }

    // Button {
    //     id: closeButton

    //     text: translate.tr("k_close")
    //     anchors.top: parent.top
    //     anchors.right: parent.right
    //     anchors.rightMargin: 10
    //     visible: dateContainer.showDatePicker
    //     onClicked: {
    //         dateContainer.showDatePicker = false;
    //         tableRow.height = 50;
    //     }
    // }

}
