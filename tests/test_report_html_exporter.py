"""Tests for the HTML report exporter."""

from __future__ import annotations

import base64
from pathlib import Path

from cadicalc.report.html_exporter import export_report_to_html


def test_export_report_to_html_writes_basic_document(tmp_path: Path) -> None:
    """Ensure a simple report creates an HTML file with the expected metadata."""
    destination = tmp_path / "report.html"
    report_data = {
        "title": "Test Report",
        "author": "Dr. Example",
        "date": "2025-11-10",
        "sections": [
            {
                "name": "Summary",
                "type": "text",
                "content": "Patient is in good condition.",
            }
        ],
    }

    result = export_report_to_html(report_data, destination)

    assert destination.exists()
    html_content = destination.read_text(encoding="utf-8")
    assert "<h1>Test Report</h1>" in html_content
    assert "Dr. Example" in html_content
    assert result.warnings == []


def test_export_report_embeds_local_image(tmp_path: Path) -> None:
    """Verify that local image assets are embedded as data URIs."""
    png_bytes = base64.b64decode(
        "iVBORw0KGgoAAAANSUhEUgAAAAEAAAABCAAAAAA6fptVAAAACklEQVR4nGMAAQAABQABDQottAAAAABJRU5ErkJggg=="
    )
    image_path = tmp_path / "image.png"
    image_path.write_bytes(png_bytes)

    destination = tmp_path / "report_image.html"
    report_data = {
        "title": "Report With Image",
        "sections": [
            {
                "name": "Scan",
                "type": "image",
                "imageSource": image_path.as_uri(),
                "imageFileName": "image.png",
            }
        ],
    }

    result = export_report_to_html(report_data, destination)

    assert destination.exists()
    html_content = destination.read_text(encoding="utf-8")
    assert "data:image/png;base64" in html_content
    assert result.warnings == []


def test_export_report_graph_section_with_data(tmp_path: Path) -> None:
    """Verify that graph sections render parameter data as a table."""
    destination = tmp_path / "report_graph.html"
    report_data = {
        "title": "Report With Graph",
        "sections": [
            {
                "name": "Patient Parameters",
                "type": "graph",
                "content": {
                    "graphType": "Bar",
                    "selectedParameters": ["age", "bmi"],
                    "parameterData": [
                        {
                            "key": "age",
                            "actualCurrentValue": 65,
                            "actualLowerValue": 18,
                            "actualUpperValue": 100,
                            "unit": "years",
                        },
                        {
                            "key": "bmi",
                            "actualCurrentValue": 28.5,
                            "actualLowerValue": 18.5,
                            "actualUpperValue": 30,
                            "unit": "kg/m²",
                        },
                    ],
                },
            }
        ],
    }

    result = export_report_to_html(report_data, destination)

    assert destination.exists()
    html_content = destination.read_text(encoding="utf-8")
    assert "Patient Parameters" in html_content
    assert "📊 Graph Type:" in html_content
    assert "Bar" in html_content
    assert "age" in html_content
    assert "65" in html_content
    assert "18 - 100" in html_content
    assert "years" in html_content
    assert "bmi" in html_content
    assert "28.50" in html_content
    assert result.warnings == []


def test_export_report_graph_section_empty_parameters(tmp_path: Path) -> None:
    """Verify that graph sections with no parameters show appropriate message."""
    destination = tmp_path / "report_empty_graph.html"
    report_data = {
        "title": "Report With Empty Graph",
        "sections": [
            {
                "name": "Empty Graph",
                "type": "graph",
                "content": {
                    "graphType": "Radar",
                    "selectedParameters": [],
                    "parameterData": [],
                },
            }
        ],
    }

    result = export_report_to_html(report_data, destination)

    assert destination.exists()
    html_content = destination.read_text(encoding="utf-8")
    assert "No parameters selected" in html_content
    assert result.warnings == []
