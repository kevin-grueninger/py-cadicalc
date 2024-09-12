"""This script generates stub files for the 'cadicalc' module."""

import subprocess

# Generates stub files for the 'cadicalc' module.
subprocess.run(
    [
        "stubgen",
        "-p",
        "cadicalc",
        "--ignore-errors",
        "--include-docstrings",
        "--no-analysis",
        "-o",
        "stubs/",
    ]
)
