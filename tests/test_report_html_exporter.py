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
