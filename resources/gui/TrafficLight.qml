import QtQuick 2.15

Rectangle {
    id: trafficLight
    
    property var value: 50
    property var goodThreshold: 80
    property var acceptableThreshold: 60
    property var title: "Traffic Light"
    property var goodColor: "green"
    property var acceptableColor: "yellow"
    property var badColor: "red"
    
    width: parent.width
    height: parent.height
    
    Canvas {
        id: canvas
        
        anchors.fill: parent
        
        onPaint: {
            var ctx = getContext("2d");
            var width = canvas.width;
            var height = canvas.height;
            var centerX = width / 2;
            
            // Calculate dimensions
            var lightDiameter = Math.min(width, height) * 0.2;
            var spacing = lightDiameter * 0.5;
            var totalHeight = (lightDiameter * 3) + (spacing * 2);
            var startY = (height - totalHeight) / 2;
            
            // Draw background
            ctx.fillStyle = "darkgray";
            ctx.beginPath();
            ctx.roundedRect(centerX - lightDiameter * 0.7, startY - spacing, 
                            lightDiameter * 1.4, totalHeight + spacing * 2, 
                            lightDiameter * 0.3, lightDiameter * 0.3);
            ctx.fill();
            
            // Determine which light should be active based on the value
            var redActive = value < acceptableThreshold;
            var yellowActive = value >= acceptableThreshold && value < goodThreshold;
            var greenActive = value >= goodThreshold;
            
            // Draw red light
            drawLight(ctx, centerX, startY, lightDiameter, badColor, redActive);
            
            // Draw yellow light
            drawLight(ctx, centerX, startY + lightDiameter + spacing, lightDiameter, acceptableColor, yellowActive);
            
            // Draw green light
            drawLight(ctx, centerX, startY + (lightDiameter + spacing) * 2, lightDiameter, goodColor, greenActive);
            
            // Draw title
            ctx.fillStyle = "black";
            ctx.font = Math.floor(lightDiameter * 0.3) + "px Arial";
            ctx.textAlign = "center";
            ctx.textBaseline = "top";
            ctx.fillText(title, centerX, startY + totalHeight + spacing);
            
            // Draw value
            ctx.fillStyle = "black";
            ctx.font = Math.floor(lightDiameter * 0.4) + "px Arial";
            ctx.textAlign = "center";
            ctx.textBaseline = "bottom";
            ctx.fillText(value.toFixed(1), centerX, startY - spacing);
        }
        
        function drawLight(ctx, centerX, startY, diameter, color, active) {
            // Draw outer circle (border)
            ctx.beginPath();
            ctx.arc(centerX, startY + diameter/2, diameter/2, 0, Math.PI * 2);
            ctx.fillStyle = "black";
            ctx.fill();
            
            // Draw inner circle
            ctx.beginPath();
            ctx.arc(centerX, startY + diameter/2, diameter/2 * 0.9, 0, Math.PI * 2);
            
            // If active, use full color, otherwise use dimmed version
            if (active) {
                ctx.fillStyle = color;
                
                // Add glow effect for active light
                var gradient = ctx.createRadialGradient(
                    centerX, startY + diameter/2, 0,
                    centerX, startY + diameter/2, diameter/2 * 0.9
                );
                gradient.addColorStop(0, "white");
                gradient.addColorStop(0.5, color);
                gradient.addColorStop(1, color);
                ctx.fillStyle = gradient;
            } else {
                // Dim version of the color
                var dimColor;
                if (color === "red") dimColor = "rgb(100, 0, 0)";
                else if (color === "yellow") dimColor = "rgb(100, 100, 0)";
                else if (color === "green") dimColor = "rgb(0, 70, 0)";
                else dimColor = "darkgray";
                
                ctx.fillStyle = dimColor;
            }
            
            ctx.fill();
            
            // Add highlight effect (reflection)
            if (active) {
                ctx.beginPath();
                ctx.arc(centerX - diameter/6, startY + diameter/2 - diameter/6, 
                         diameter/6, 0, Math.PI * 2);
                ctx.fillStyle = "rgba(255, 255, 255, 0.7)";
                ctx.fill();
            }
        }
        
        // Trigger redraw when properties change
        onWidthChanged: requestPaint()
        onHeightChanged: requestPaint()
    }
    
    // Redraw when properties change
    onValueChanged: canvas.requestPaint()
    onGoodThresholdChanged: canvas.requestPaint()
    onAcceptableThresholdChanged: canvas.requestPaint()
    onTitleChanged: canvas.requestPaint()
}