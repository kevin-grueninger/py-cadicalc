//Horizontal bar graph with error bars

import QtQuick 2.0

Rectangle {
    id: barGraph

    property var value: undefined
    property var maxValue: undefined
    property var minValue: undefined
    property var median: undefined
    property var errorLow: undefined
    property var errorHigh: undefined
    property var title: undefined
    property var color: "green"
    property var background: "white"

    function map_range(value, in_min, in_max, out_min, out_max) {
        return (value - in_min) * (out_max - out_min) / (in_max - in_min) + out_min;
    }

    function draw_ticks(ctx, x, y, width, height, ticks, color = "black", tick_labels = true, tick_min = 0, tick_max = 100) {
        ctx.fillStyle = color;
        var tickWidth = 2;
        var label_offset = 25;
        var tick_label = (barGraph.maxValue - barGraph.minValue) / ticks;
        for (var i = 0; i <= ticks; i++) {
            var tick_x = x + i * width / ticks - tickWidth / 2;
            ctx.fillRect(tick_x, y, tickWidth, height);
            if (tick_labels) {
                // center the text on the tick
                ctx.textAlign = "center";
                ctx.fillText(Math.round(i * tick_label + barGraph.minValue), tick_x, y + height + label_offset);
            }
        }
    }

    function draw_bar(ctx, x, y, width, height, color = "green") {
        ctx.fillStyle = color;
        ctx.fillRect(x, y, width, height);
    }

    function draw_error_bars(ctx, x, y, width, height, errorLow, errorHigh, color = "red", lineWidth = 200) {
        var effectiveMin = (barGraph.minValue === undefined || barGraph.minValue === null) ? 0 : barGraph.minValue;
        var effectiveMax = (barGraph.maxValue === undefined || barGraph.maxValue === null || barGraph.maxValue === effectiveMin)
                ? effectiveMin + 1
                : barGraph.maxValue;

        var clampedLow = (errorLow === undefined || errorLow === null) ? effectiveMin : Math.max(effectiveMin, Math.min(effectiveMax, errorLow));
        var clampedHigh = (errorHigh === undefined || errorHigh === null) ? effectiveMax : Math.max(effectiveMin, Math.min(effectiveMax, errorHigh));

        var errorLowPosition = map_range(clampedLow, effectiveMin, effectiveMax, 0, width);
        var errorHighPosition = map_range(clampedHigh, effectiveMin, effectiveMax, 0, width);
        var radius = 5;
        if (errorHighPosition - errorLowPosition <= radius * 2)
            return ;

        //Draw the error bars, errorLow and errorHigh are offstes from x
        ctx.lineWidth = lineWidth;
        ctx.strokeStyle = color;
        ctx.fillStyle = color;
        ctx.beginPath();
        ctx.arc(x + errorLowPosition, y + height / 2, radius, 0, Math.PI * 2, false);
        ctx.stroke();
        ctx.beginPath();
        ctx.moveTo(x + errorLowPosition, y + height / 2);
        ctx.arc(x + errorHighPosition, y + height / 2, radius, 0, Math.PI * 2, false);
        ctx.fill();
        ctx.stroke();
    }

    function draw_median(ctx, x, y, width, height, median, color = "blue") {
        var effectiveMin = (barGraph.minValue === undefined || barGraph.minValue === null) ? 0 : barGraph.minValue;
        var effectiveMax = (barGraph.maxValue === undefined || barGraph.maxValue === null || barGraph.maxValue === effectiveMin)
                ? effectiveMin + 1
                : barGraph.maxValue;
        var clampedMedian = (median === undefined || median === null) ? effectiveMin : Math.max(effectiveMin, Math.min(effectiveMax, median));
        var medianPosition = map_range(clampedMedian, effectiveMin, effectiveMax, 0, width);
        ctx.fillStyle = color;
        ctx.strokeStyle = color;
        ctx.lineWidth = 2;
        ctx.beginPath();
        ctx.moveTo(x + medianPosition, y + height / 2 - 5);
        ctx.arc(x + medianPosition, y + height / 2, 5, 0, Math.PI * 2, false);
        ctx.fill();
        ctx.stroke();
    }

    function is_error_enabled() {
        return (barGraph.errorLow != undefined && barGraph.errorHigh != undefined && barGraph.errorLow != barGraph.errorHigh);
    }

    width: parent.width
    height: parent.height

    Canvas {
        id: canvas
        width: parent.width
        height: parent.height
        onPaint: {
            var ctx = getContext("2d");
            ctx.clearRect(0, 0, width, height);
            
            // Calculate dynamic font size based on available space
            var titleFontSize = Math.max(10, Math.min(14, barGraph.height * 0.12));
            var topMargin = titleFontSize + 15;  // Space for title + padding
            var bottomMargin = 35;  // Space for tick labels
            var horizontalMargin = 10;
            var graphWidth = barGraph.width - 2 * horizontalMargin;
            var graphHeight = barGraph.height - topMargin - bottomMargin;
            
            // Draw title at the top with proper spacing
            ctx.fillStyle = "black";
            ctx.font = titleFontSize + "px Arial";
            ctx.textAlign = "center";
            ctx.textBaseline = "top";
            ctx.fillText(barGraph.title || "", barGraph.width / 2, 5);
            
            // blank bar first
            barGraph.draw_bar(ctx, horizontalMargin, topMargin, graphWidth, graphHeight, barGraph.background);
            // draw the value bar
            var safeValue = (barGraph.value === undefined || barGraph.value === null) ? 0 : barGraph.value;
            var safeMin = (barGraph.minValue === undefined || barGraph.minValue === null) ? 0 : barGraph.minValue;
            var safeMax = (barGraph.maxValue === undefined || barGraph.maxValue === null || barGraph.maxValue === safeMin)
                ? safeMin + 1
                : barGraph.maxValue;

            safeValue = Math.max(safeMin, Math.min(safeMax, safeValue));

            var value_width = map_range(safeValue, safeMin, safeMax, 0, graphWidth);
            barGraph.draw_bar(ctx, horizontalMargin, topMargin, value_width, graphHeight, barGraph.color);
            // then the tick marks
            barGraph.draw_ticks(ctx, horizontalMargin, topMargin, graphWidth, graphHeight, 10, "black", true, safeMin, safeMax);
            if (barGraph.is_error_enabled())
                barGraph.draw_error_bars(ctx, horizontalMargin, topMargin, graphWidth, graphHeight, barGraph.errorLow, barGraph.errorHigh, "red", 2);

            if (barGraph.median != undefined)
                barGraph.draw_median(ctx, horizontalMargin, topMargin, graphWidth, graphHeight, barGraph.median, "blue");

        }
    }

    onValueChanged: canvas.requestPaint()
    onMinValueChanged: canvas.requestPaint()
    onMaxValueChanged: canvas.requestPaint()
    onMedianChanged: canvas.requestPaint()
    onErrorLowChanged: canvas.requestPaint()
    onErrorHighChanged: canvas.requestPaint()
    onTitleChanged: canvas.requestPaint()
    onColorChanged: canvas.requestPaint()
    onBackgroundChanged: canvas.requestPaint()
    onWidthChanged: canvas.requestPaint()
    onHeightChanged: canvas.requestPaint()

}
