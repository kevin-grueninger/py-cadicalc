"""Create railroad diagrams for all parsers in cadicalc.parsers.rules."""

import os

from pyparsing.core import ParserElement
from pyparsing.diagram import railroad_to_html, to_railroad

import cadicalc.parsers.rules as rules_module

docs_dir = "docs"
os.makedirs(docs_dir, exist_ok=True)


def fetch_parsers() -> dict[str, ParserElement]:
    """Fetch parsers from the cadicalc.parsers.rules module."""
    return {
        name: parser
        for name, parser in vars(rules_module).items()
        if isinstance(parser, ParserElement)
    }


def generate_railroad_diagrams() -> None:
    """Generate railroad diagrams for all parsers and save them as HTML files."""
    for name, parser in fetch_parsers().items():
        railroad = to_railroad(parser)
        output_path = os.path.join(docs_dir, f"{name}_railroad.html")
        with open(output_path, "w") as fp:
            fp.write(railroad_to_html(railroad))
        print(f"`{name}` railroad diagram generated at: {output_path}")  # noqa: T201


if __name__ == "__main__":
    generate_railroad_diagrams()
