import Cadicalc 1.0
import QtQuick 2.0

Rectangle {
    property Component currentView: horizontalBarGraph
    property var bcnBioGraphData: []

    width: 800
    height: 600
    color: "lightgrey"

    Loader {
        id: mainLoader

        width: parent.width
        height: parent.height
        sourceComponent: currentView
    }

    Component {
        id: horizontalBarGraph

        Column {
            id: barGraphContainer

            spacing: 10

            Repeater {
                model: bcnBioGraphData

                delegate: HorizontalBarGraph {
                    lowerValue: modelData.lowerValue
                    upperValue: modelData.upperValue
                    currentValue: modelData.currentValue
                    barColor: "green"
                    upperBarColor: "lightgreen"
                    errorBarLow: modelData.medianValue
                    errorBarHigh: modelData.medianValue
                }

            }

        }

    }
    
    Connections {
        target: patientDataModel
        function onPatientLoaded() {
            root.bcnBioGraphData = patientDataModel.get_bcn_bio_graph_data();
        }
    }

}
