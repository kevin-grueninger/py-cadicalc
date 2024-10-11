"""This script generates stub files for the 'cadicalc' module if there are staged files."""

import subprocess
import sys

# Check for staged files or use files from args as override
if len(sys.argv) > 1:
    files = sys.argv[1:]
else:
    result = subprocess.run(
        ["git", "diff", "--name-only", "--cached"], capture_output=True, text=True
    )
    files = result.stdout.strip().split("\n")

if files and any("cadicalc" in file for file in files):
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
else:
    # Run stubgen on all files in the 'cadicalc' module if there are no relevant files.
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
