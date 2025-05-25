import QtQuick 2.15
import QtQuick.Window 2.15
import QtQuick.Controls 2.15
import Gui 1.0 // For CButton, CTextField, ContentRect etc. used by Report.qml

// Report.qml is made available as 'Report' because its directory
// (resources/gui) will be added as an import path by dev_main.py.

ApplicationWindow {
    width: 800
    height: 700 // Adjusted height to better fit content
    visible: true
    title: "Report Component Test Runner"

    Report {
        id: reportComponent
        anchors.fill: parent
        // You can set properties of Report.qml here for testing if needed
        // Example:
        // graphListModel: [{}, {}] // To start with two sections
    }
}
