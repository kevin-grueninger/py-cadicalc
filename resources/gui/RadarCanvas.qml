import QtCharts 2.15
import QtQuick 2.15
import QtQuick.Controls 2.15
import QtQuick.Layouts 1.15

Rectangle {
    property var values: [.3, .75, .9, .2, .5, .1]
    property var labels: []

    width: 800
    height: 800

    Canvas {
        id: canvas
        anchors.fill: parent

        // Calculate the radius based on the smaller dimension
        property real baseRadius: Math.min(width, height) * 0.4 // Use 40% of the smaller dimension

        onPaint: {
            var ctx = getContext("2d");
            var centerX = width / 2
            var centerY = height / 2

            // Draw the outline of the radar graph
            ctx.linewidth = 1
            ctx.strokeStyle = "blue"
            ctx.fillStyle = "lightblue"
            ctx.beginPath()
            var angle_step = 2 * Math.PI / values.length;
            
            // Move to first point
            var firstRadius = values[0] * baseRadius
            var firstX = Math.cos(-Math.PI / 2) * firstRadius + centerX
            var firstY = Math.sin(-Math.PI / 2) * firstRadius + centerY
            ctx.moveTo(firstX, firstY)
            
            // Connect to all other points
            for (var i = 1; i <= values.length; i++) {
                var idx = i % values.length
                var radius = values[idx] * baseRadius
                var x = Math.cos(angle_step * idx - Math.PI / 2) * radius + centerX
                var y = Math.sin(angle_step * idx - Math.PI / 2) * radius + centerY
                ctx.lineTo(x, y)
            }
            ctx.closePath()
            ctx.fill()
            ctx.stroke()

            // Draw and connect the value lines
            ctx.linewidth = 8
            ctx.strokeStyle = "black"
            ctx.beginPath()
            
            for (var i = 0; i < values.length; i++) {
                var angle = (i * 2 * Math.PI / values.length) - Math.PI / 2
                var x = centerX + baseRadius * Math.cos(angle)
                var y = centerY + baseRadius * Math.sin(angle)
                
                if (i === 0)
                    ctx.moveTo(x, y)
                else
                    ctx.lineTo(x, y)
            }
            ctx.closePath()
            ctx.stroke()

            // Draw the scale circles
            for (var i = 0; i < 3; i++) {
                ctx.linewidth = 1
                ctx.strokeStyle = "black"
                ctx.beginPath()
                var scale = (i + 1) * 0.25
                ctx.setLineDash([5, 5])
                for (var j = 0; j < values.length; j++) {
                    var angle = (j * 2 * Math.PI / values.length) - Math.PI / 2
                    var x = centerX + (baseRadius * scale) * Math.cos(angle)
                    var y = centerY + (baseRadius * scale) * Math.sin(angle)
                    
                    if (j === 0)
                        ctx.moveTo(x, y)
                    else
                        ctx.lineTo(x, y)
                }
                ctx.closePath()
                ctx.stroke()
                
                ctx.setLineDash([])
                ctx.fillStyle = "black"
                ctx.font = Math.floor(baseRadius * 0.08) + "px Arial"
                ctx.textAlign = "left"
                ctx.fillText((scale * 100).toFixed(0) + "%", 
                           centerX + (baseRadius * scale) + 5, 
                           centerY)
            }
        // Draw 100% label
        ctx.fillStyle = "black"
        ctx.font = Math.floor(baseRadius * 0.08) + "px Arial"
        ctx.textAlign = "left"
        ctx.fillText("100%", centerX + baseRadius + 5, centerY)
        
        // Draw lines from center outwards
        ctx.lineWidth = 1
        ctx.strokeStyle = "black"
        ctx.setLineDash([])

        for (var i = 0; i < values.length; i++) {
            var angle = (i * 2 * Math.PI / values.length) - Math.PI / 2
            ctx.beginPath()
            ctx.moveTo(centerX, centerY)
            ctx.lineTo(
                centerX + baseRadius * Math.cos(angle),
                centerY + baseRadius * Math.sin(angle)
            )
            ctx.stroke()
        }

        // Draw value labels
        ctx.fillStyle = "black"
        ctx.font = Math.floor(baseRadius * 0.08) + "px Arial"

        for (var i = 0; i < values.length; i++) {
            var angle = (i * 2 * Math.PI / values.length) - Math.PI / 2
            var labelRadius = baseRadius * 1.1  // Position labels slightly outside the radar
            var x = centerX + labelRadius * Math.cos(angle)
            var y = centerY + labelRadius * Math.sin(angle)
            
            // Adjust text alignment based on position
            if (Math.cos(angle) > 0.1) {
                ctx.textAlign = "left"
            } else if (Math.cos(angle) < -0.1) {
                ctx.textAlign = "right"
            } else {
                ctx.textAlign = "center"
            }
            
            // Adjust vertical alignment
            if (Math.sin(angle) > 0) {
                ctx.textBaseline = "top"
            } else {
                ctx.textBaseline = "bottom"
            }
            
            ctx.fillText(labels[i] || `Value ${i + 1}`, x, y)
        }


        }


        // Trigger redraw when size changes
        onWidthChanged: requestPaint()
        onHeightChanged: requestPaint()
    }
}
