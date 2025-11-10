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
        _render_section(section, warnings, index)
        for index, section in enumerate(sections, 1)
    )

    meta_block_parts: list[str] = []
    if author:
        meta_block_parts.append(f"<li><strong>Author:</strong> {html_escape(author)}</li>")
    if date:
        meta_block_parts.append(f"<li><strong>Date:</strong> {html_escape(date)}</li>")
    meta_block = (
        ""
        if not meta_block_parts
        else "<ul class=\"report-meta\">" + "".join(meta_block_parts) + "</ul>"
    )

    return HTML_TEMPLATE.format(
        title=title,
        heading=title,
        meta_block=meta_block,
        sections=section_markup or "<p class=\"empty-report\">No sections available.</p>",
    )


def _render_section(section: Mapping[str, Any] | object, warnings: list[str], index: int) -> str:
    if not isinstance(section, Mapping):
        warnings.append(f"Section #{index} is not a mapping and will be skipped.")
        return ""

    name = str(section.get("name", "Section")).strip() or f"Section {index}"
    section_type = str(section.get("type", "text")).lower()
    heading = html_escape(name)

    if section_type == "image":
        body_markup = _render_image_section(section, warnings, index)
    else:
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
            return "<p class=\"empty-section\">No content provided.</p>"
        return "".join(f"<p>{html_escape(line)}</p>" for line in lines)

    if isinstance(content, Mapping):
        items = "".join(
            f"<dt>{html_escape(str(key))}</dt><dd>{html_escape(str(value))}</dd>"
            for key, value in content.items()
        )
        if items:
            return f"<dl class=\"section-data\">{items}</dl>"
        return "<p class=\"empty-section\">No content provided.</p>"

    warnings.append(f"Section #{index} has unsupported content type '{type(content).__name__}'.")
    return f"<pre>{html_escape(str(content))}</pre>"


def _render_image_section(section: Mapping[str, Any], warnings: list[str], index: int) -> str:
    source = str(
        section.get("imageSource")
        or section.get("content", {}).get("imageSource")
        or ""
    ).strip()
    file_name = str(
        section.get("imageFileName")
        or section.get("content", {}).get("imageFileName")
        or ""
    ).strip()

    if not source:
        warnings.append(f"Image section #{index} does not include an image source.")
        return "<p class=\"empty-section\">Image source missing.</p>"

    data_uri = _try_embed_image(source, warnings)
    if data_uri:
        alt_text = html_escape(file_name or "Report image")
        return (
            "<figure><img src=\"{0}\" alt=\"{1}\" />"
            "<figcaption>{1}</figcaption></figure>".format(data_uri, alt_text)
        )

    escaped_source = html_escape(source)
    warnings.append(f"Falling back to external reference for image section #{index}: {source}")
    return (
        "<figure><img src=\"{0}\" alt=\"{1}\" /></figure>".format(
            escaped_source,
            html_escape(file_name or "Report image"),
        )
    )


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
