//Horizontal bar graph with error bars

import QtQuick 2.0
import QtQuick.Layouts 2.15

Rectangle {
    id: barGraph

    property var value: 0
    property var maxValue: 100
    property var minValue: 0
    property var median: 50
    property var errorLow: 0
    property var errorHigh: 0
    property var title: ""

    function draw_ticks(ctx: Context2D, x: real, y: real, width: real, height: real, ticks: int, color: string = "black") {
        ctx.fillStyle = color;
        for (var i = 0; i < ticks; i++) {
            ctx.fillRect(x + i * width / ticks, y, width / ticks, height);
        }
    }

    function draw_bar(ctx: Context2D, x: real, y: real, width: real, height: real, color: string = "green") {
        ctx.fillStyle = color;
        ctx.fillRect(x, y, width, height);
    }

    function draw_error_bars(ctx: Context2D, x: real, y: real, width: real, height: real, errorLow: real, errorHigh: real, color: string = "red", lineWidth: real = 2) {
        //Draw the error bars, errorLow and errorHigh are offstes from x
        ctx.strokeStyle = color;
        ctx.lineWidth = lineWidth;
        // Draw the upper and lower error bars as vertical lines
        ctx.drawLine(x + errorLow, y, x + errorLow, y + height);
        ctx.drawLine(x + errorHigh, y, x + errorHigh, y + height);
    }

    Layout.fillWidth: true
    Layout.fillHeight: true

    Canvas {
        Layout.fillWidth: true
        Layout.fillHeight: true
        onPaint: {
            var ctx = getContext("2d");
            ctx.fillStyle = "black";
            ctx.font = "bold 12px Arial";
            ctx.fillText(barGraph.title, 10, 20);
            ctx.fillText(barGraph.minValue, 10, 40);
            ctx.fillText(barGraph.maxValue, barGraph.width - 30, 40);
            ctx.fillText(barGraph.median, barGraph.width / 2 - 10, 40);
            ctx.fillText(barGraph.errorLow, 10, 60);
            ctx.fillText(barGraph.errorHigh, barGraph.width - 30, 60);
            ctx.fillStyle = "blue";
            ctx.fillRect(10, 70, barGraph.width - 20, 20);
            ctx.fillStyle = "lightblue";
            ctx.fillRect(10, 70, barGraph.width - 20, 10);
            ctx.fillStyle = "red";
            ctx.fillRect(10, 70, barGraph.width - 20, 5);
            ctx.fillRect(10, 85, barGraph.width - 20, 5);
        }
    }

}
