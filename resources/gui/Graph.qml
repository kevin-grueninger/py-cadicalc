import Cadicalc 1.0
import Cadicalc 1.0
import QtQuick 2.0

Rectangle {
    // Loader {
    //     id: mainLoader
    //     width: parent.width
    //     height: parent.height
    //     sourceComponent: currentView
    // }

    property Component currentView: barGraph

    width: 800
    height: 600
    color: "lightgrey"

    Rectangle {
        color: "black"
        
        anchors.fill: parent
        
        BarGraph {

        }

    }

    Component {
        id: barGraph

        BarGraph {
            Component.onCompleted: {
                plot([1, 2, 3], [10, 20, 30]);
            }
        }

    }

    Component {
        id: graphImage

        Image {
            source: "../images/image.png"
            width: parent.width
            height: parent.height
            fillMode: Image.PreserveAspectFit
        }

    }

    Component {
        id: graphCanvas

        Canvas {
            property var data: []

            width: parent.width
            height: parent.height
            anchors.top: parent.top
            anchors.bottom: parent.bottom
            anchors.left: parent.left
            anchors.right: parent.right
            onPaint: {
                var ctx = getContext("2d");
                ctx.clearRect(0, 0, width, height);
                ctx.beginPath();
                ctx.moveTo(0, height);
                ctx.lineTo(width, height);
                ctx.stroke();
                ctx.moveTo(0, 0);
                ctx.lineTo(0, height);
                ctx.stroke();
                ctx.closePath();
                ctx.beginPath();
                ctx.moveTo(0, height);
                for (var i = 0; i < data.length; i++) {
                    ctx.lineTo(i * width / data.length, height - data[i]);
                }
                ctx.stroke();
                ctx.closePath();
            }
        }

    }

}
