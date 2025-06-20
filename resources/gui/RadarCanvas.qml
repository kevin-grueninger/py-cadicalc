import QtQuick 2.15

Rectangle {
    // anchors.centerIn: parent
    // width: Math.max(400, parent.width)
    // height: Math.max(400, parent.height)
    // anchors.fill: parent

    property var values: []
    property var medians: []
    property var labels: []

    Canvas {
        id: canvas

        // Calculate the radius based on the smaller dimension
        property real baseRadius: Math.min(width, height) * 0.4

        width: parent.width
        height: parent.height
        anchors.fill: parent
        onPaint: {
            var ctx = getContext("2d");
            var centerX = width / 2;
            var centerY = height / 2;
            // Check if we have valid data
            if (!values || values.length === 0) {
                // Draw a message indicating no data
                ctx.fillStyle = "gray";
                ctx.font = "16px Arial";
                ctx.textAlign = "center";
                ctx.textBaseline = "middle";
                ctx.fillText("No data available", centerX, centerY);
                return ;
            }
            // Draw the outline of the radar graph
            ctx.linewidth = 1;
            ctx.strokeStyle = "blue";
            ctx.fillStyle = "lightblue";
            ctx.beginPath();
            var angle_step = 2 * Math.PI / values.length;
            // Move to first point
            var firstRadius = Math.max(0, Math.min(1, values[0] || 0)) * baseRadius;
            var firstX = Math.cos(-Math.PI / 2) * firstRadius + centerX;
            var firstY = Math.sin(-Math.PI / 2) * firstRadius + centerY;
            ctx.moveTo(firstX, firstY);
            // Connect to all other points
            for (var i = 1; i <= values.length; i++) {
                var idx = i % values.length;
                var radius = Math.max(0, Math.min(1, values[idx] || 0)) * baseRadius;
                var x = Math.cos(angle_step * idx - Math.PI / 2) * radius + centerX;
                var y = Math.sin(angle_step * idx - Math.PI / 2) * radius + centerY;
                ctx.lineTo(x, y);
            }
            ctx.closePath();
            ctx.fill();
            ctx.stroke();
            // Draw median values polygon if we have median data
            if (medians && medians.length === values.length) {
                ctx.linewidth = 4;
                ctx.strokeStyle = "darkgreen";
                ctx.setLineDash([3, 3]);
                ctx.beginPath();
                // Move to first median point
                var firstMedianRadius = Math.max(0, Math.min(1, medians[0] || 0)) * baseRadius;
                var firstMedianX = Math.cos(-Math.PI / 2) * firstMedianRadius + centerX;
                var firstMedianY = Math.sin(-Math.PI / 2) * firstMedianRadius + centerY;
                ctx.moveTo(firstMedianX, firstMedianY);
                // Connect to all other median points
                for (var i = 1; i <= medians.length; i++) {
                    var idx = i % medians.length;
                    var radius = Math.max(0, Math.min(1, medians[idx] || 0)) * baseRadius;
                    var x = Math.cos(angle_step * idx - Math.PI / 2) * radius + centerX;
                    var y = Math.sin(angle_step * idx - Math.PI / 2) * radius + centerY;
                    ctx.lineTo(x, y);
                }
                ctx.closePath();
                ctx.stroke();
                ctx.setLineDash([]);
            }
            // Draw and connect the value lines
            ctx.linewidth = 8;
            ctx.strokeStyle = "black";
            ctx.beginPath();
            for (var i = 0; i < values.length; i++) {
                var angle = (i * 2 * Math.PI / values.length) - Math.PI / 2;
                var x = centerX + baseRadius * Math.cos(angle);
                var y = centerY + baseRadius * Math.sin(angle);
                if (i === 0)
                    ctx.moveTo(x, y);
                else
                    ctx.lineTo(x, y);
            }
            ctx.closePath();
            ctx.stroke();
            // Draw the scale circles
            for (var i = 0; i < 3; i++) {
                ctx.linewidth = 1;
                ctx.strokeStyle = "black";
                ctx.beginPath();
                var scale = (i + 1) * 0.25;
                ctx.setLineDash([5, 5]);
                for (var j = 0; j < values.length; j++) {
                    var angle = (j * 2 * Math.PI / values.length) - Math.PI / 2;
                    var x = centerX + (baseRadius * scale) * Math.cos(angle);
                    var y = centerY + (baseRadius * scale) * Math.sin(angle);
                    if (j === 0)
                        ctx.moveTo(x, y);
                    else
                        ctx.lineTo(x, y);
                }
                ctx.closePath();
                ctx.stroke();
                ctx.setLineDash([]);
                ctx.fillStyle = "black";
                ctx.font = Math.floor(baseRadius * 0.08) + "px Arial";
                ctx.textAlign = "left";
                ctx.fillText((scale * 100).toFixed(0) + "%", centerX + (baseRadius * scale) + 5, centerY);
            }
            // Draw 100% label
            ctx.fillStyle = "black";
            ctx.font = Math.floor(baseRadius * 0.08) + "px Arial";
            ctx.textAlign = "left";
            ctx.fillText("100%", centerX + baseRadius + 5, centerY);
            // Draw lines from center outwards
            ctx.lineWidth = 1;
            ctx.strokeStyle = "black";
            ctx.setLineDash([]);
            for (var i = 0; i < values.length; i++) {
                var angle = (i * 2 * Math.PI / values.length) - Math.PI / 2;
                ctx.beginPath();
                ctx.moveTo(centerX, centerY);
                ctx.lineTo(centerX + baseRadius * Math.cos(angle), centerY + baseRadius * Math.sin(angle));
                ctx.stroke();
            }
            // Draw value labels
            ctx.fillStyle = "black";
            ctx.font = Math.floor(baseRadius * 0.08) + "px Arial";
            for (var i = 0; i < values.length; i++) {
                var angle = (i * 2 * Math.PI / values.length) - Math.PI / 2;
                var labelRadius = baseRadius * 1.1; // Position labels slightly outside the radar
                var x = centerX + labelRadius * Math.cos(angle);
                var y = centerY + labelRadius * Math.sin(angle);
                // Adjust text alignment based on position
                if (Math.cos(angle) > 0.1)
                    ctx.textAlign = "left";
                else if (Math.cos(angle) < -0.1)
                    ctx.textAlign = "right";
                else
                    ctx.textAlign = "center";
                // Adjust vertical alignment
                if (Math.sin(angle) > 0)
                    ctx.textBaseline = "top";
                else
                    ctx.textBaseline = "bottom";
                ctx.fillText(labels[i] || `Value ${i + 1}`, x, y);
            }
            // Draw legend
            var legendX = centerX - baseRadius;
            var legendY = centerY + baseRadius * 1.1;
            // Patient values legend
            ctx.fillStyle = "lightblue";
            ctx.fillRect(legendX, legendY, 20, 20);
            ctx.strokeStyle = "blue";
            ctx.strokeRect(legendX, legendY, 20, 20);
            ctx.fillStyle = "black";
            ctx.textAlign = "left";
            ctx.textBaseline = "middle";
            ctx.fillText("Patient Values", legendX + 30, legendY + 10);
            // Median values legend
            ctx.strokeStyle = "darkgreen";
            ctx.setLineDash([3, 3]);
            ctx.beginPath();
            ctx.moveTo(legendX, legendY + 40);
            ctx.lineTo(legendX + 20, legendY + 40);
            ctx.stroke();
            ctx.setLineDash([]);
            ctx.fillText("Median Values", legendX + 30, legendY + 40);
        }
        // Trigger redraw when size changes
        onWidthChanged: requestPaint()
        onHeightChanged: requestPaint()
    }

}
