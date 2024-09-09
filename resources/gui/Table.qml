// The table view containing the patients test data

import QtQuick 2.15
import QtQuick.Controls 2.15

TableView {
    id: tableView

    width: 800
    height: 600
    model: patientDataModel
    anchors.fill: parent

    Rectangle {
        Repeater {
            model: patientDataModel

            delegate: Loader {
                property var model: model

                sourceComponent: tableRow
            }

        }

    }

}
