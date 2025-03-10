#!/usr/bin/env python
# -*- coding: utf-8 -*-
import os

from pyparsing.core import ParserElement
from pyparsing.diagram import railroad_to_html, to_railroad

from cadicalc.rules import expression, si_unit, time_unit, unit

docs_dir = "docs"
os.makedirs(docs_dir, exist_ok=True)

# Generate diagrams for multiple parser elements
parsers: dict[str, ParserElement] = {
    "expression": expression,
    "unit": unit,
    "si_unit": si_unit,
    "time_unit": time_unit,
}

for name, parser in parsers.items():
    railroad = to_railroad(parser)
    output_path = os.path.join(docs_dir, f"{name}_railroad.html")
    with open(output_path, "w") as fp:
        fp.write(railroad_to_html(railroad))
    print(f"{name} railroad diagram generated at: {output_path}")
