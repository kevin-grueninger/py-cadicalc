// Gauge graph component to display a single data point in a gauge format
// from and to given clock positions
import QtQuick 2.15

Rectangle {
    id: gaugeGraph

    property var value: 45
    property var maxValue: 84
    property var minValue: 33
    property var median: undefined
    property var errorLow: undefined
    property var errorHigh: undefined
    property var title: undefined
    property var band_low: minValue + (maxValue - minValue) * 0.1 //undefined
    property var band_high: maxValue - (maxValue - minValue) * 0.1 //undefined
    property var band_low_color: "lightgreen"
    property var band_high_color: "red"

    function map_range(value, in_min, in_max, out_min, out_max) {
        return (value - in_min) * (out_max - out_min) / (in_max - in_min) + out_min;
    }

    function draw_outline(ctx, x, y, width, height, color = "black", lineWidth = 2) {
        // draw the circle outline
        ctx.lineWidth = lineWidth;
        ctx.strokeStyle = color;
        ctx.beginPath();
        ctx.arc(x, y, width / 2, 0, Math.PI * 2, false);
        ctx.stroke();
    }

    function draw_color_region(ctx, x, y, radius, start_angle = 0, end_angle = 2 * Math.PI, color = "green", depth = 0.1, outerRadius = 1) {
        // depth in percent of radius
        var outerRadius = Math.round(radius * outerRadius);
        var innerRadius = outerRadius - Math.round(depth * radius);
        var start_innerX = x + Math.cos(start_angle) * innerRadius;
        var start_innerY = y + Math.sin(start_angle) * innerRadius;
        var start_outerX = x + Math.cos(start_angle) * outerRadius;
        var start_outerY = y + Math.sin(start_angle) * outerRadius;
        var end_innerX = x + Math.cos(end_angle) * innerRadius;
        var end_innerY = y + Math.sin(end_angle) * innerRadius;
        var end_outerX = x + Math.cos(end_angle) * outerRadius;
        var end_outerY = y + Math.sin(end_angle) * outerRadius;
        ctx.fillStyle = color;
        ctx.lineWidth = 2;
        ctx.beginPath();
        ctx.moveTo(start_innerX, start_innerY);
        ctx.lineTo(start_outerX, start_outerY);
        ctx.arc(x, y, outerRadius, start_angle, end_angle, false);
        ctx.lineTo(end_outerX, end_outerY);
        ctx.arc(x, y, innerRadius, end_angle, start_angle, true);
        ctx.closePath();
        ctx.fill();
    }

    function draw_ticks(ctx, centerX, centerY, radius, numTicks, depth, color = "black", tick_labels = true, tick_min = 0, tick_max = 100, start_angle = 0, end_angle = 2 * Math.PI) {
        ctx.strokeStyle = color;
        ctx.fillStyle = color;
        ctx.lineWidth = 2;
        var angleRange = end_angle - start_angle;
        var angleStep = angleRange / (numTicks); // Adjust for inclusive range
        var label_offset = 15;
        var tick_label_step = (tick_max - tick_min) / (numTicks); // Adjust for inclusive range
        for (var i = 0; i <= numTicks; i++) {
            var angle = start_angle + i * angleStep;
            var outerX = centerX + Math.cos(angle) * radius;
            var outerY = centerY + Math.sin(angle) * radius;
            var innerX = centerX + Math.cos(angle) * (radius - depth);
            var innerY = centerY + Math.sin(angle) * (radius - depth);
            // Draw the tick line
            ctx.beginPath();
            ctx.moveTo(outerX, outerY);
            ctx.lineTo(innerX, innerY);
            ctx.stroke();
            // Draw the tick label
            if (tick_labels) {
                var labelX = centerX + Math.cos(angle) * (radius - depth - label_offset);
                var labelY = centerY + Math.sin(angle) * (radius - depth - label_offset);
                ctx.textAlign = "center";
                ctx.textBaseline = "middle";
                ctx.fillText(Math.round(tick_min + i * tick_label_step), labelX, labelY);
            }
        }
    }

    function draw_needle(ctx, centerX, centerY, radius, angle, color = "black", depth = 1, shape = "diamond") {
        ctx.fillStyle = color;
        ctx.lineWidth = 2;
        ctx.beginPath();
        var vx = centerX + Math.cos(angle) * radius;
        var vy = centerY + Math.sin(angle) * radius;
        ctx.beginPath();
        ctx.moveTo(centerX, centerY);
        ctx.lineTo(vx, vy);
        ctx.closePath();
        ctx.stroke();
    }

    onValueChanged: canvas.requestPaint()
    onMinValueChanged: canvas.requestPaint()
    onMaxValueChanged: canvas.requestPaint()
    onMedianChanged: canvas.requestPaint()
    onErrorLowChanged: canvas.requestPaint()
    onErrorHighChanged: canvas.requestPaint()
    onTitleChanged: canvas.requestPaint()
    onBand_lowChanged: canvas.requestPaint()
    onBand_highChanged: canvas.requestPaint()
    onWidthChanged: canvas.requestPaint()
    onHeightChanged: canvas.requestPaint()

    Canvas {
        Canvas {
            id: canvas

            width: parent.width
            height: parent.height
            onPaint: {
                var width = canvas.width;
                var height = canvas.height;
                var centerX = width / 2;
                var centerY = height / 2;
                var radius = Math.min(width, height) * 0.4;
                // start angle at the bottom (-90 degrees)
                var start_angle = -Math.PI - Math.PI / 4;
                var end_angle = Math.PI / 4;
                // Draw the gauge background
                var safeMin = (gaugeGraph.minValue === undefined || gaugeGraph.minValue === null) ? 0 : gaugeGraph.minValue;
                var safeMax = (gaugeGraph.maxValue === undefined || gaugeGraph.maxValue === null || gaugeGraph.maxValue === safeMin) ? safeMin + 1 : gaugeGraph.maxValue;
                var safeBandLow = (gaugeGraph.band_low === undefined || gaugeGraph.band_low === null) ? safeMin + (safeMax - safeMin) * 0.1 : Math.max(safeMin, Math.min(safeMax, gaugeGraph.band_low));
                var safeBandHigh = (gaugeGraph.band_high === undefined || gaugeGraph.band_high === null) ? safeMax - (safeMax - safeMin) * 0.1 : Math.max(safeMin, Math.min(safeMax, gaugeGraph.band_high));
                var safeValue = (gaugeGraph.value === undefined || gaugeGraph.value === null) ? (safeMin + safeMax) / 2 : Math.max(safeMin, Math.min(safeMax, gaugeGraph.value));
                ctx.fillStyle = "lightgray";
                ctx.beginPath();
                ctx.arc(centerX, centerY, radius, 0, Math.PI * 2);
                ctx.fill();
                // and the color regions
                gaugeGraph.draw_color_region(ctx, centerX, centerY, radius, start_angle, end_angle, "#39e600", 0.5, 1);
                // low
                gaugeGraph.draw_color_region(ctx, centerX, centerY, radius, start_angle, end_angle, "#39e600", 0.5, 1);
                gaugeGraph.draw_color_region(ctx, centerX, centerY, radius, start_angle, low_region_end, gaugeGraph.band_low_color, 0.5, 1);
                var low_region_end = start_angle + (end_angle - start_angle) * (safeBandLow - safeMin) / (safeMax - safeMin);
                gaugeGraph.draw_color_region(ctx, centerX, centerY, radius, start_angle, low_region_end, gaugeGraph.band_low_color, 0.5, 1);
                gaugeGraph.draw_color_region(ctx, centerX, centerY, radius, high_region_start, end_angle, gaugeGraph.band_high_color, 0.5, 1);
                var high_region_start = start_angle + (end_angle - start_angle) * (safeBandHigh - safeMin) / (safeMax - safeMin);
                gaugeGraph.draw_color_region(ctx, centerX, centerY, radius, high_region_start, end_angle, gaugeGraph.band_high_color, 0.5, 1);
                gaugeGraph.draw_outline(ctx, centerX, centerY, radius * 2, radius * 2, "black", 2);
                // draw the ticks
                gaugeGraph.draw_ticks(ctx, centerX, centerY, radius, 10, 5, "black", true, gaugeGraph.minValue, gaugeGraph.maxValue, start_angle, end_angle);
                // Draw the gauge value
                gaugeGraph.draw_ticks(ctx, centerX, centerY, radius, 10, 5, "black", true, safeMin, safeMax, start_angle, end_angle);
                value_angle = Math.max(start_angle, Math.min(end_angle, value_angle)); // Clamp the angle to the range
                var value_angle = start_angle + (end_angle - start_angle) * (safeValue - safeMin) / (safeMax - safeMin);
                ctx.fillStyle = "green";
                var angle = (value - minValue) / (maxValue - minValue) * Math.PI * 2 - Math.PI / 2;
                ctx.beginPath();
                var angle = (safeValue - safeMin) / (safeMax - safeMin) * Math.PI * 2 - Math.PI / 2;
                ctx.lineTo(centerX + Math.cos(angle) * radius, centerY + Math.sin(angle) * radius);
                ctx.lineTo(centerX, centerY);
                ctx.fill();
                // Draw the title
                ctx.fillStyle = "black";
                ctx.textAlign = "center";
                ctx.fillText(title, centerX, centerY - radius - 10);
            }
        }

    }

}
