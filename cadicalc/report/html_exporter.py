"""Utilities for exporting report data to HTML."""

from __future__ import annotations

import base64
import mimetypes
import sys
from dataclasses import dataclass
from html import escape as html_escape
from pathlib import Path
from typing import Any, Mapping
from urllib.parse import ParseResult, unquote, urlparse


@dataclass
class ExportReportResult:
    """Result information returned after exporting a report."""

    warnings: list[str]


def export_report_to_html(report: Mapping[str, Any], destination: Path) -> ExportReportResult:
    """Render a report dictionary to HTML and write it to *destination*.

    Args:
        report: Structured report data created by the QML view.
        destination: The file path to write the HTML document to.

    Returns:
        ExportReportResult with any non-fatal warnings collected during export.
    """
    warnings: list[str] = []
    html_document = _render_html_document(report, warnings)

    destination.parent.mkdir(parents=True, exist_ok=True)
    destination.write_text(html_document, encoding="utf-8")

    return ExportReportResult(warnings=warnings)


def _render_html_document(report: Mapping[str, Any], warnings: list[str]) -> str:
    title = html_escape(str(report.get("title", "Medical Report")))
    author = str(report.get("author", "")).strip()
    date = str(report.get("date", "")).strip()

    sections_param = report.get("sections", [])
    if isinstance(sections_param, list):
        sections = sections_param
    else:
        warnings.append("Sections payload is not a list; export will omit section data.")
        sections = []

    section_markup = "\n".join(
        _render_section(section, warnings, index) for index, section in enumerate(sections, 1)
    )

    meta_block_parts: list[str] = []
    if author:
        meta_block_parts.append(f"<li><strong>Author:</strong> {html_escape(author)}</li>")
    if date:
        meta_block_parts.append(f"<li><strong>Date:</strong> {html_escape(date)}</li>")
    meta_block = (
        ""
        if not meta_block_parts
        else '<ul class="report-meta">' + "".join(meta_block_parts) + "</ul>"
    )

    return HTML_TEMPLATE.format(
        title=title,
        heading=title,
        meta_block=meta_block,
        sections=section_markup or '<p class="empty-report">No sections available.</p>',
    )


def _render_section(section: Mapping[str, Any] | object, warnings: list[str], index: int) -> str:
    if not isinstance(section, Mapping):
        warnings.append(f"Section #{index} is not a mapping and will be skipped.")
        return ""

    name = str(section.get("name", "Section")).strip() or f"Section {index}"
    section_type = str(section.get("type", "text")).lower()
    heading = html_escape(name)

    match section_type:
        case "image":
            body_markup = _render_image_section(section, warnings, index)
        case "score":
            body_markup = _render_score_section(section, warnings, index)
        case "graph":
            body_markup = _render_graph_section(section, warnings, index)
        case _:
            body_markup = _render_text_section(section, warnings, index)

    return f"""
<section class=\"report-section\">
  <h2>{heading}</h2>
  <div class=\"section-body\">
    {body_markup}
  </div>
</section>
""".strip()


def _render_text_section(section: Mapping[str, Any], warnings: list[str], index: int) -> str:
    content = section.get("content", "")

    if isinstance(content, str):
        lines = [line.strip() for line in content.splitlines() if line.strip()]
        if not lines:
            return '<p class="empty-section">No content provided.</p>'
        return "".join(f"<p>{html_escape(line)}</p>" for line in lines)

    if isinstance(content, Mapping):
        items = "".join(
            f"<dt>{html_escape(str(key))}</dt><dd>{html_escape(str(value))}</dd>"
            for key, value in content.items()
        )
        if items:
            return f'<dl class="section-data">{items}</dl>'
        return '<p class="empty-section">No content provided.</p>'

    warnings.append(f"Section #{index} has unsupported content type '{type(content).__name__}'.")
    return f"<pre>{html_escape(str(content))}</pre>"


def _render_image_section(section: Mapping[str, Any], warnings: list[str], index: int) -> str:
    source = str(
        section.get("imageSource") or section.get("content", {}).get("imageSource") or ""
    ).strip()
    file_name = str(
        section.get("imageFileName") or section.get("content", {}).get("imageFileName") or ""
    ).strip()

    if not source:
        warnings.append(f"Image section #{index} does not include an image source.")
        return '<p class="empty-section">Image source missing.</p>'

    data_uri = _try_embed_image(source, warnings)
    if data_uri:
        alt_text = html_escape(file_name or "Report image")
        return '<figure><img src="{0}" alt="{1}" /><figcaption>{1}</figcaption></figure>'.format(
            data_uri, alt_text
        )

    escaped_source = html_escape(source)
    warnings.append(f"Falling back to external reference for image section #{index}: {source}")
    return '<figure><img src="{0}" alt="{1}" /></figure>'.format(
        escaped_source,
        html_escape(file_name or "Report image"),
    )


def _render_score_section(section: Mapping[str, Any], warnings: list[str], index: int) -> str:
    """Render a score section with customization data."""
    content = section.get("content", {})
    if not isinstance(content, Mapping):
        warnings.append(f"Score section #{index} has invalid content type.")
        return '<p class="empty-section">Score data unavailable.</p>'

    score_name = html_escape(str(content.get("scoreName", "Score")))
    custom_label = str(content.get("customLabel", "")).strip()
    custom_description = str(content.get("customDescription", "")).strip()
    custom_severity = str(content.get("customSeverity", "")).strip()
    selected_output_var = str(content.get("selectedOutputVariable", "")).strip()

    # Use custom label if provided, otherwise use score name
    display_label = html_escape(custom_label if custom_label else score_name)

    # Determine color based on custom severity or results
    score_color = _get_score_color(custom_severity, content.get("scoreResults"))

    # Extract the main score value
    score_value = _extract_score_value(content, selected_output_var)

    # Build the score display
    parts = []

    # Score card with color
    parts.append(f"""
    <div class="score-card" style="background-color: {score_color}; color: white; padding: 20px; border-radius: 8px; margin-bottom: 15px;">
        <h3 style="margin: 0 0 10px 0; font-size: 18px;">{display_label}</h3>
        <div style="font-size: 32px; font-weight: bold;">{html_escape(score_value)}</div>
        <div style="font-size: 14px; margin-top: 5px; opacity: 0.9;">{_get_risk_label(custom_severity)}</div>
    </div>
    """)

    # Description
    if custom_description:
        parts.append(f"<p><strong>Description:</strong> {html_escape(custom_description)}</p>")
    elif content.get("scoreResults") and content["scoreResults"].get("description"):
        default_desc = str(content["scoreResults"]["description"])
        parts.append(f"<p><strong>Description:</strong> {html_escape(default_desc)}</p>")

    # Output description
    if content.get("scoreResults") and content["scoreResults"].get("output_description"):
        output_desc = str(content["scoreResults"]["output_description"])
        parts.append(f"<p><strong>Output:</strong> {html_escape(output_desc)}</p>")

    # Show selected output variable if customized
    if selected_output_var:
        parts.append(f"<p><em>Displaying: {html_escape(selected_output_var)}</em></p>")

    return "\n".join(parts)


def _render_graph_section(section: Mapping[str, Any], warnings: list[str], index: int) -> str:
    """Render a graph section with canvas-based visualization and parameter data table."""
    content = section.get("content", {})
    
    # Handle case where content is a string (fallback message from QML)
    if isinstance(content, str):
        if content and content != "No content available for this section":
            return f"<p>{html_escape(content)}</p>"
        warnings.append(f"Graph section #{index} has no graph data saved.")
        return '<p class="empty-section">No graph data available. Select parameters and they will be saved automatically.</p>'
    
    if not isinstance(content, Mapping):
        warnings.append(f"Graph section #{index} has invalid content type: {type(content).__name__}.")
        return '<p class="empty-section">Graph data unavailable.</p>'

    graph_type = str(content.get("graphType", "Bar"))
    selected_parameters = content.get("selectedParameters", [])
    parameter_data = content.get("parameterData", [])

    if not selected_parameters and not parameter_data:
        return '<p class="empty-section">No parameters selected for this graph.</p>'

    parts = []

    # Graph type indicator
    graph_icons = {
        "Bar": "📊",
        "Radar": "🕸️",
        "Gauge": "⏱️",
        "TrafficLight": "🚦",
    }
    icon = graph_icons.get(graph_type, "📈")
    parts.append(f'<p><strong>{icon} Graph Type:</strong> {html_escape(graph_type)}</p>')

    # Render the canvas-based graph if we have parameter data
    if parameter_data and isinstance(parameter_data, list):
        canvas_id = f"graph-canvas-{index}"
        
        # Prepare data for JavaScript
        import json
        js_data = json.dumps(parameter_data)
        
        # Determine canvas dimensions based on graph type
        if graph_type == "Bar":
            # Bar graph needs height based on number of parameters
            num_params = len(parameter_data)
            canvas_height = max(200, num_params * 80 + 40)
            canvas_html = f'<canvas id="{canvas_id}" width="600" height="{canvas_height}" style="max-width: 100%; border: 1px solid #ddd; border-radius: 4px; background: #fff;"></canvas>'
        elif graph_type == "Radar":
            canvas_html = f'<canvas id="{canvas_id}" width="500" height="500" style="max-width: 100%; border: 1px solid #ddd; border-radius: 4px; background: #fff;"></canvas>'
        elif graph_type == "Gauge":
            # Gauge - grid of gauges
            num_params = len(parameter_data)
            cols = min(3, num_params)
            rows = (num_params + cols - 1) // cols
            canvas_width = cols * 220
            canvas_height = rows * 220
            canvas_html = f'<canvas id="{canvas_id}" width="{canvas_width}" height="{canvas_height}" style="max-width: 100%; border: 1px solid #ddd; border-radius: 4px; background: #fff;"></canvas>'
        elif graph_type == "TrafficLight":
            # Traffic light - grid layout
            num_params = len(parameter_data)
            cols = min(4, num_params)
            rows = (num_params + cols - 1) // cols
            canvas_width = cols * 120
            canvas_height = rows * 200
            canvas_html = f'<canvas id="{canvas_id}" width="{canvas_width}" height="{canvas_height}" style="max-width: 100%; border: 1px solid #ddd; border-radius: 4px; background: #fff;"></canvas>'
        else:
            canvas_html = f'<canvas id="{canvas_id}" width="600" height="400" style="max-width: 100%; border: 1px solid #ddd; border-radius: 4px; background: #fff;"></canvas>'
        
        parts.append(f'<div class="graph-canvas-container">{canvas_html}</div>')
        
        # Add JavaScript to render the graph
        js_render_call = _get_graph_render_js(graph_type, canvas_id, js_data)
        parts.append(f'<script>{js_render_call}</script>')

    # Also render parameter data as a table (fallback/detail view)
    if parameter_data and isinstance(parameter_data, list):
        parts.append('<details class="graph-data-details"><summary>View Data Table</summary>')
        parts.append('<table class="graph-data-table">')
        parts.append("<thead><tr>")
        parts.append("<th>Parameter</th>")
        parts.append("<th>Value</th>")
        parts.append("<th>Range</th>")
        parts.append("<th>Unit</th>")
        parts.append("</tr></thead>")
        parts.append("<tbody>")

        for param in parameter_data:
            if not isinstance(param, dict):
                continue

            param_name = html_escape(str(param.get("key", param.get("param", "Unknown"))))
            current_value = param.get("actualCurrentValue", param.get("value", "N/A"))
            lower_bound = param.get("actualLowerValue", param.get("lowerBound", ""))
            upper_bound = param.get("actualUpperValue", param.get("upperBound", ""))
            unit = html_escape(str(param.get("unit", "")))

            # Format the value
            if isinstance(current_value, (int, float)):
                value_str = f"{current_value:.2f}" if isinstance(current_value, float) else str(
                    current_value
                )
            else:
                value_str = html_escape(str(current_value))

            # Format the range
            if lower_bound != "" and upper_bound != "":
                range_str = f"{lower_bound} - {upper_bound}"
            else:
                range_str = "-"

            # Determine if value is in range for coloring
            value_class = ""
            if isinstance(current_value, (int, float)) and lower_bound != "" and upper_bound != "":
                try:
                    if float(lower_bound) <= current_value <= float(upper_bound):
                        value_class = ' class="in-range"'
                    else:
                        value_class = ' class="out-of-range"'
                except (ValueError, TypeError):
                    pass

            parts.append(
                f"<tr><td>{param_name}</td><td{value_class}>{value_str}</td>"
                f"<td>{html_escape(range_str)}</td><td>{unit}</td></tr>"
            )

        parts.append("</tbody></table>")
        parts.append("</details>")
    elif selected_parameters:
        # Fallback: just list the selected parameters
        params_list = ", ".join(html_escape(str(p)) for p in selected_parameters)
        parts.append(f"<p><strong>Selected Parameters:</strong> {params_list}</p>")

    return "\n".join(parts)


def _get_graph_render_js(graph_type: str, canvas_id: str, js_data: str) -> str:
    """Generate JavaScript code to render the graph on canvas."""
    if graph_type == "Bar":
        return f"""
(function() {{
    var canvas = document.getElementById('{canvas_id}');
    var ctx = canvas.getContext('2d');
    var data = {js_data};
    
    var margin = {{ top: 20, right: 30, bottom: 20, left: 120 }};
    var barHeight = 50;
    var barSpacing = 30;
    var graphWidth = canvas.width - margin.left - margin.right;
    
    data.forEach(function(param, i) {{
        var y = margin.top + i * (barHeight + barSpacing);
        var minVal = param.actualLowerValue !== undefined ? param.actualLowerValue : 0;
        var maxVal = param.actualUpperValue !== undefined ? param.actualUpperValue : 100;
        var value = param.actualCurrentValue !== undefined ? param.actualCurrentValue : 0;
        var median = param.actualMedianValue;
        
        // Clamp value to range
        var clampedValue = Math.max(minVal, Math.min(maxVal, value));
        var valueWidth = ((clampedValue - minVal) / (maxVal - minVal)) * graphWidth;
        
        // Draw label
        ctx.fillStyle = '#333';
        ctx.font = '12px Arial';
        ctx.textAlign = 'right';
        ctx.textBaseline = 'middle';
        var label = param.key || param.param || 'Unknown';
        ctx.fillText(label, margin.left - 10, y + barHeight / 2);
        
        // Draw background bar
        ctx.fillStyle = '#e0e0e0';
        ctx.fillRect(margin.left, y, graphWidth, barHeight);
        
        // Draw value bar
        ctx.fillStyle = (value >= minVal && value <= maxVal) ? '#4caf50' : '#f44336';
        ctx.fillRect(margin.left, y, valueWidth, barHeight);
        
        // Draw median marker if available
        if (median !== undefined && median !== null) {{
            var medianX = margin.left + ((median - minVal) / (maxVal - minVal)) * graphWidth;
            ctx.fillStyle = '#2196f3';
            ctx.beginPath();
            ctx.arc(medianX, y + barHeight / 2, 6, 0, Math.PI * 2);
            ctx.fill();
        }}
        
        // Draw ticks
        ctx.strokeStyle = '#999';
        ctx.lineWidth = 1;
        for (var t = 0; t <= 10; t++) {{
            var tickX = margin.left + (t / 10) * graphWidth;
            ctx.beginPath();
            ctx.moveTo(tickX, y + barHeight);
            ctx.lineTo(tickX, y + barHeight + 5);
            ctx.stroke();
        }}
        
        // Draw min/max labels
        ctx.fillStyle = '#666';
        ctx.font = '10px Arial';
        ctx.textAlign = 'left';
        ctx.fillText(minVal.toFixed(0), margin.left, y + barHeight + 15);
        ctx.textAlign = 'right';
        ctx.fillText(maxVal.toFixed(0), margin.left + graphWidth, y + barHeight + 15);
        
        // Draw value on bar
        ctx.fillStyle = '#fff';
        ctx.font = 'bold 12px Arial';
        ctx.textAlign = 'center';
        ctx.fillText(value.toFixed(1), margin.left + valueWidth / 2, y + barHeight / 2 + 4);
    }});
}})();
"""
    elif graph_type == "Radar":
        return f"""
(function() {{
    var canvas = document.getElementById('{canvas_id}');
    var ctx = canvas.getContext('2d');
    var data = {js_data};
    
    var centerX = canvas.width / 2;
    var centerY = canvas.height / 2;
    var radius = Math.min(centerX, centerY) * 0.7;
    var numPoints = data.length;
    
    if (numPoints === 0) return;
    
    var angleStep = (2 * Math.PI) / numPoints;
    
    // Calculate normalized values (0-1)
    var values = data.map(function(p) {{
        var min = p.actualLowerValue !== undefined ? p.actualLowerValue : 0;
        var max = p.actualUpperValue !== undefined ? p.actualUpperValue : 100;
        var val = p.actualCurrentValue !== undefined ? p.actualCurrentValue : 0;
        return Math.max(0, Math.min(1, (val - min) / (max - min)));
    }});
    
    var medians = data.map(function(p) {{
        var min = p.actualLowerValue !== undefined ? p.actualLowerValue : 0;
        var max = p.actualUpperValue !== undefined ? p.actualUpperValue : 100;
        var med = p.actualMedianValue;
        if (med === undefined || med === null) return null;
        return Math.max(0, Math.min(1, (med - min) / (max - min)));
    }});
    
    // Draw scale circles
    ctx.strokeStyle = '#ddd';
    ctx.setLineDash([5, 5]);
    [0.25, 0.5, 0.75, 1.0].forEach(function(scale) {{
        ctx.beginPath();
        for (var i = 0; i <= numPoints; i++) {{
            var angle = i * angleStep - Math.PI / 2;
            var x = centerX + Math.cos(angle) * radius * scale;
            var y = centerY + Math.sin(angle) * radius * scale;
            if (i === 0) ctx.moveTo(x, y);
            else ctx.lineTo(x, y);
        }}
        ctx.closePath();
        ctx.stroke();
    }});
    ctx.setLineDash([]);
    
    // Draw axis lines
    ctx.strokeStyle = '#ccc';
    ctx.lineWidth = 1;
    for (var i = 0; i < numPoints; i++) {{
        var angle = i * angleStep - Math.PI / 2;
        ctx.beginPath();
        ctx.moveTo(centerX, centerY);
        ctx.lineTo(centerX + Math.cos(angle) * radius, centerY + Math.sin(angle) * radius);
        ctx.stroke();
    }}
    
    // Draw values polygon
    ctx.fillStyle = 'rgba(33, 150, 243, 0.3)';
    ctx.strokeStyle = '#2196f3';
    ctx.lineWidth = 2;
    ctx.beginPath();
    for (var i = 0; i <= numPoints; i++) {{
        var idx = i % numPoints;
        var angle = idx * angleStep - Math.PI / 2;
        var r = values[idx] * radius;
        var x = centerX + Math.cos(angle) * r;
        var y = centerY + Math.sin(angle) * r;
        if (i === 0) ctx.moveTo(x, y);
        else ctx.lineTo(x, y);
    }}
    ctx.closePath();
    ctx.fill();
    ctx.stroke();
    
    // Draw medians polygon if available
    var hasMedians = medians.some(function(m) {{ return m !== null; }});
    if (hasMedians) {{
        ctx.strokeStyle = 'rgba(76, 175, 80, 0.8)';
        ctx.setLineDash([4, 4]);
        ctx.lineWidth = 2;
        ctx.beginPath();
        for (var i = 0; i <= numPoints; i++) {{
            var idx = i % numPoints;
            var angle = idx * angleStep - Math.PI / 2;
            var m = medians[idx] !== null ? medians[idx] : 0.5;
            var r = m * radius;
            var x = centerX + Math.cos(angle) * r;
            var y = centerY + Math.sin(angle) * r;
            if (i === 0) ctx.moveTo(x, y);
            else ctx.lineTo(x, y);
        }}
        ctx.closePath();
        ctx.stroke();
        ctx.setLineDash([]);
    }}
    
    // Draw labels
    ctx.fillStyle = '#333';
    ctx.font = '11px Arial';
    for (var i = 0; i < numPoints; i++) {{
        var angle = i * angleStep - Math.PI / 2;
        var labelRadius = radius * 1.15;
        var x = centerX + Math.cos(angle) * labelRadius;
        var y = centerY + Math.sin(angle) * labelRadius;
        
        ctx.textAlign = Math.cos(angle) > 0.1 ? 'left' : Math.cos(angle) < -0.1 ? 'right' : 'center';
        ctx.textBaseline = Math.sin(angle) > 0 ? 'top' : 'bottom';
        
        var label = data[i].key || data[i].param || 'Unknown';
        ctx.fillText(label, x, y);
    }}
    
    // Draw legend
    var legendY = canvas.height - 30;
    ctx.fillStyle = 'rgba(33, 150, 243, 0.3)';
    ctx.fillRect(20, legendY, 15, 15);
    ctx.strokeStyle = '#2196f3';
    ctx.strokeRect(20, legendY, 15, 15);
    ctx.fillStyle = '#333';
    ctx.textAlign = 'left';
    ctx.textBaseline = 'middle';
    ctx.fillText('Patient Values', 40, legendY + 7);
    
    if (hasMedians) {{
        ctx.strokeStyle = '#4caf50';
        ctx.setLineDash([4, 4]);
        ctx.beginPath();
        ctx.moveTo(120, legendY + 7);
        ctx.lineTo(140, legendY + 7);
        ctx.stroke();
        ctx.setLineDash([]);
        ctx.fillText('Median', 145, legendY + 7);
    }}
}})();
"""
    elif graph_type == "Gauge":
        return f"""
(function() {{
    var canvas = document.getElementById('{canvas_id}');
    var ctx = canvas.getContext('2d');
    var data = {js_data};
    
    var cols = Math.min(3, data.length);
    var cellWidth = canvas.width / cols;
    var cellHeight = 220;
    
    data.forEach(function(param, i) {{
        var col = i % cols;
        var row = Math.floor(i / cols);
        var centerX = col * cellWidth + cellWidth / 2;
        var centerY = row * cellHeight + cellHeight / 2 + 10;
        var radius = Math.min(cellWidth, cellHeight) * 0.32;
        
        var minVal = param.actualLowerValue !== undefined ? param.actualLowerValue : 0;
        var maxVal = param.actualUpperValue !== undefined ? param.actualUpperValue : 100;
        var value = param.actualCurrentValue !== undefined ? param.actualCurrentValue : 0;
        var clampedValue = Math.max(minVal, Math.min(maxVal, value));
        
        var startAngle = -Math.PI - Math.PI / 4;
        var endAngle = Math.PI / 4;
        var angleRange = endAngle - startAngle;
        
        // Draw background arc
        ctx.fillStyle = '#e0e0e0';
        ctx.beginPath();
        ctx.arc(centerX, centerY, radius, 0, Math.PI * 2);
        ctx.fill();
        
        // Draw colored regions
        var lowThresh = minVal + (maxVal - minVal) * 0.1;
        var highThresh = maxVal - (maxVal - minVal) * 0.1;
        
        // Green (good) region
        ctx.fillStyle = '#4caf50';
        ctx.beginPath();
        ctx.moveTo(centerX, centerY);
        ctx.arc(centerX, centerY, radius, startAngle, endAngle);
        ctx.closePath();
        ctx.fill();
        
        // Yellow (low) region
        var lowAngle = startAngle + angleRange * ((lowThresh - minVal) / (maxVal - minVal));
        ctx.fillStyle = '#ffeb3b';
        ctx.beginPath();
        ctx.moveTo(centerX, centerY);
        ctx.arc(centerX, centerY, radius, startAngle, lowAngle);
        ctx.closePath();
        ctx.fill();
        
        // Red (high) region
        var highAngle = startAngle + angleRange * ((highThresh - minVal) / (maxVal - minVal));
        ctx.fillStyle = '#f44336';
        ctx.beginPath();
        ctx.moveTo(centerX, centerY);
        ctx.arc(centerX, centerY, radius, highAngle, endAngle);
        ctx.closePath();
        ctx.fill();
        
        // Draw outline
        ctx.strokeStyle = '#333';
        ctx.lineWidth = 2;
        ctx.beginPath();
        ctx.arc(centerX, centerY, radius, startAngle, endAngle);
        ctx.stroke();
        
        // Draw needle
        var valueAngle = startAngle + angleRange * ((clampedValue - minVal) / (maxVal - minVal));
        var needleLength = radius * 0.8;
        var tipX = centerX + Math.cos(valueAngle) * needleLength;
        var tipY = centerY + Math.sin(valueAngle) * needleLength;
        
        ctx.fillStyle = '#333';
        ctx.beginPath();
        ctx.moveTo(centerX - 4, centerY);
        ctx.lineTo(tipX, tipY);
        ctx.lineTo(centerX + 4, centerY);
        ctx.closePath();
        ctx.fill();
        
        // Center circle
        ctx.fillStyle = '#555';
        ctx.beginPath();
        ctx.arc(centerX, centerY, 6, 0, Math.PI * 2);
        ctx.fill();
        
        // Draw title at top
        ctx.fillStyle = '#333';
        ctx.font = '12px Arial';
        ctx.textAlign = 'center';
        ctx.textBaseline = 'top';
        var label = param.key || param.param || 'Unknown';
        ctx.fillText(label, centerX, row * cellHeight + 8);
        
        // Draw min/max labels
        ctx.font = '10px Arial';
        ctx.fillStyle = '#666';
        var minLabelX = centerX + Math.cos(startAngle) * (radius + 15);
        var minLabelY = centerY + Math.sin(startAngle) * (radius + 15);
        ctx.textAlign = 'right';
        ctx.textBaseline = 'middle';
        ctx.fillText(minVal.toFixed(0), minLabelX, minLabelY);
        
        var maxLabelX = centerX + Math.cos(endAngle) * (radius + 15);
        var maxLabelY = centerY + Math.sin(endAngle) * (radius + 15);
        ctx.textAlign = 'left';
        ctx.fillText(maxVal.toFixed(0), maxLabelX, maxLabelY);
        
        // Draw value below gauge
        ctx.fillStyle = '#333';
        ctx.font = 'bold 14px Arial';
        ctx.textAlign = 'center';
        ctx.textBaseline = 'top';
        ctx.fillText(value.toFixed(1), centerX, centerY + radius + 20);
    }});
}})();
"""
    elif graph_type == "TrafficLight":
        return f"""
(function() {{
    var canvas = document.getElementById('{canvas_id}');
    var ctx = canvas.getContext('2d');
    var data = {js_data};
    
    var cols = Math.min(4, data.length);
    var cellWidth = canvas.width / cols;
    var cellHeight = 200;
    var lightDiameter = Math.min(cellWidth, cellHeight) * 0.18;
    var spacing = lightDiameter * 0.5;
    
    function drawLight(ctx, cx, cy, diameter, color, active) {{
        // Outer circle
        ctx.fillStyle = '#222';
        ctx.beginPath();
        ctx.arc(cx, cy, diameter / 2, 0, Math.PI * 2);
        ctx.fill();
        
        // Inner circle
        ctx.beginPath();
        ctx.arc(cx, cy, diameter / 2 * 0.85, 0, Math.PI * 2);
        
        if (active) {{
            var gradient = ctx.createRadialGradient(cx, cy, 0, cx, cy, diameter / 2 * 0.85);
            gradient.addColorStop(0, '#fff');
            gradient.addColorStop(0.4, color);
            gradient.addColorStop(1, color);
            ctx.fillStyle = gradient;
        }} else {{
            var dimColors = {{ red: 'rgb(80, 0, 0)', yellow: 'rgb(80, 80, 0)', green: 'rgb(0, 60, 0)' }};
            ctx.fillStyle = dimColors[color] || '#333';
        }}
        ctx.fill();
    }}
    
    data.forEach(function(param, i) {{
        var col = i % cols;
        var row = Math.floor(i / cols);
        var centerX = col * cellWidth + cellWidth / 2;
        var baseY = row * cellHeight + 35;
        
        var minVal = param.actualLowerValue !== undefined ? param.actualLowerValue : 0;
        var maxVal = param.actualUpperValue !== undefined ? param.actualUpperValue : 100;
        var value = param.actualCurrentValue !== undefined ? param.actualCurrentValue : 50;
        var median = param.actualMedianValue;
        
        // Calculate thresholds
        var goodThresh = median !== undefined ? median : minVal + (maxVal - minVal) * 0.8;
        var acceptThresh = median !== undefined ? median * 0.7 : minVal + (maxVal - minVal) * 0.5;
        
        // Determine which light is active
        var redActive = value < acceptThresh;
        var yellowActive = value >= acceptThresh && value < goodThresh;
        var greenActive = value >= goodThresh;
        
        // Draw traffic light housing
        var housingWidth = lightDiameter * 1.4;
        var housingHeight = lightDiameter * 3 + spacing * 2 + lightDiameter * 0.6;
        ctx.fillStyle = '#444';
        ctx.beginPath();
        ctx.roundRect(centerX - housingWidth / 2, baseY, housingWidth, housingHeight, 8);
        ctx.fill();
        
        // Draw lights
        var lightY = baseY + lightDiameter * 0.8;
        drawLight(ctx, centerX, lightY, lightDiameter, 'red', redActive);
        drawLight(ctx, centerX, lightY + lightDiameter + spacing, lightDiameter, 'yellow', yellowActive);
        drawLight(ctx, centerX, lightY + (lightDiameter + spacing) * 2, lightDiameter, 'green', greenActive);
        
        // Draw title
        ctx.fillStyle = '#333';
        ctx.font = '11px Arial';
        ctx.textAlign = 'center';
        ctx.textBaseline = 'top';
        var label = param.key || param.param || 'Unknown';
        ctx.fillText(label, centerX, row * cellHeight + 5);
        
        // Draw value below housing
        ctx.font = 'bold 11px Arial';
        ctx.fillText(value.toFixed(1), centerX, baseY + housingHeight + 5);
    }});
}})();
"""
    else:
        # Default fallback - simple text
        return f"""
(function() {{
    var canvas = document.getElementById('{canvas_id}');
    var ctx = canvas.getContext('2d');
    ctx.fillStyle = '#666';
    ctx.font = '14px Arial';
    ctx.textAlign = 'center';
    ctx.fillText('Graph type "{graph_type}" not supported for canvas rendering', canvas.width / 2, canvas.height / 2);
}})();
"""


def _get_score_color(custom_severity: str, score_results: Any) -> str:
    """Determine the color for the score display."""
    if custom_severity:
        severity_colors = {
            "neutral": "#757575",  # Gray
            "low": "#4caf50",  # Green
            "moderate": "#ff9800",  # Orange
            "high": "#f44336",  # Red
        }
        return severity_colors.get(custom_severity.lower(), "#2196f3")

    # Fallback to automatic determination from results
    if isinstance(score_results, dict):
        category = str(score_results.get("risk_category", "")).lower()
        if "low" in category:
            return "#4caf50"
        elif "moderate" in category:
            return "#ff9800"
        elif "high" in category:
            return "#f44336"

    return "#2196f3"  # Default blue


def _get_risk_label(custom_severity: str) -> str:
    """Get the risk label text."""
    if not custom_severity:
        return "Risk Assessment"

    labels = {
        "neutral": "Neutral",
        "low": "Low Risk",
        "moderate": "Moderate Risk",
        "high": "High Risk",
    }
    return labels.get(custom_severity.lower(), "Risk Assessment")


def _extract_score_value(content: Mapping[str, Any], selected_var: str) -> str:
    """Extract the score value to display."""
    score_results = content.get("scoreResults")
    if not isinstance(score_results, dict):
        return "N/A"

    # Try selected output variable first
    if selected_var:
        # Check top-level
        if selected_var in score_results:
            value = score_results[selected_var]
            return _format_score_value(value)

        # Check in results sub-object
        if "results" in score_results and isinstance(score_results["results"], dict):
            if selected_var in score_results["results"]:
                value = score_results["results"][selected_var]
                return _format_score_value(value)

    # Fallback to automatic detection
    if "score" in score_results:
        return _format_score_value(score_results["score"])

    if "results" in score_results and isinstance(score_results["results"], dict):
        results = score_results["results"]
        # Try common output variables
        for key in ["final_risk_score", "total_score", "mortality_1yr", "final_stroke_risk"]:
            if key in results:
                return _format_score_value(results[key])

    return "N/A"


def _format_score_value(value: Any) -> str:
    """Format a score value for display."""
    if value is None:
        return "N/A"

    if isinstance(value, (int, float)):
        # Format with 1 decimal place for percentages/scores
        return f"{value:.1f}"

    return str(value)


def _try_embed_image(source: str, warnings: list[str]) -> str | None:
    parsed = urlparse(source)

    if parsed.scheme in {"http", "https"}:
        return None

    local_path = _path_from_source(parsed)
    if local_path is None or not local_path.exists():
        warnings.append(f"Image file not found: {source}")
        return None

    mime_type, _ = mimetypes.guess_type(local_path.name)
    if not mime_type:
        warnings.append(f"Could not determine MIME type for image: {local_path}")
        return None

    image_bytes = local_path.read_bytes()
    encoded = base64.b64encode(image_bytes).decode("ascii")
    return f"data:{mime_type};base64,{encoded}"


def _path_from_source(parsed: ParseResult) -> Path | None:
    if parsed.scheme == "file":
        path_str = unquote(parsed.path)
        if parsed.netloc:
            path_str = f"//{parsed.netloc}{path_str}"
        if (
            sys.platform.startswith("win")
            and path_str.startswith("/")
            and len(path_str) > 2
            and path_str[2] == ":"
        ):
            path_str = path_str.lstrip("/")
        return Path(path_str)

    if parsed.scheme == "":
        return Path(unquote(parsed.path or parsed.geturl()))

    return None


HTML_TEMPLATE = """<!DOCTYPE html>
<html lang=\"en\">
<head>
  <meta charset=\"utf-8\" />
  <title>{title}</title>
  <style>
    :root {{ color-scheme: light dark; }}
    body {{
      font-family: "Segoe UI", Arial, sans-serif;
      margin: 2rem;
      color: #222;
      background-color: #fff;
    }}
    .report-meta {{
      list-style: none;
      padding: 0;
      margin: 0 0 1rem 0;
    }}
    .report-meta li {{
      margin-bottom: 0.25rem;
    }}
    .report-section {{
      border: 1px solid #d0d0d0;
      border-radius: 8px;
      padding: 1rem;
      margin-bottom: 1.5rem;
      background-color: #fafafa;
    }}
    .report-section h2 {{
      margin-top: 0;
    }}
    .section-body p {{
      line-height: 1.5;
      margin: 0.5rem 0;
    }}
    .section-data {{
      display: grid;
      grid-template-columns: max-content 1fr;
      column-gap: 1rem;
      row-gap: 0.5rem;
    }}
    .section-data dt {{
      font-weight: bold;
    }}
    .section-data dd {{
      margin: 0;
    }}
    figure {{
      margin: 0;
    }}
    figure img {{
      max-width: 100%;
      height: auto;
      border: 1px solid #ccc;
      border-radius: 4px;
      background-color: #fff;
    }}
    figure figcaption {{
      font-size: 0.85rem;
      margin-top: 0.25rem;
      color: #555;
    }}
    .empty-section {{
      color: #888;
      font-style: italic;
    }}
    .empty-report {{
      color: #888;
      font-style: italic;
      border: 1px dashed #ccc;
      padding: 1rem;
      text-align: center;
    }}
    .graph-data-table {{
      width: 100%;
      border-collapse: collapse;
      margin-top: 0.5rem;
    }}
    .graph-data-table th,
    .graph-data-table td {{
      border: 1px solid #d0d0d0;
      padding: 0.5rem;
      text-align: left;
    }}
    .graph-data-table th {{
      background-color: #e8e8e8;
      font-weight: bold;
    }}
    .graph-data-table tr:nth-child(even) {{
      background-color: #f5f5f5;
    }}
    .graph-data-table .in-range {{
      color: #4caf50;
      font-weight: bold;
    }}
    .graph-data-table .out-of-range {{
      color: #f44336;
      font-weight: bold;
    }}
    .graph-canvas-container {{
      margin: 1rem 0;
      text-align: center;
    }}
    .graph-canvas-container canvas {{
      display: inline-block;
    }}
    .graph-data-details {{
      margin-top: 1rem;
      border: 1px solid #ddd;
      border-radius: 4px;
      padding: 0.5rem;
      background: #f9f9f9;
    }}
    .graph-data-details summary {{
      cursor: pointer;
      font-weight: bold;
      color: #555;
      padding: 0.5rem;
    }}
    .graph-data-details summary:hover {{
      color: #2196f3;
    }}
  </style>
</head>
<body>
  <header>
    <h1>{heading}</h1>
    {meta_block}
  </header>
  <main>
    {sections}
  </main>
</body>
</html>
"""
