"""This script generates stub files for the 'cadicalc' module if there are staged files."""

import subprocess
import sys

# Check for staged files
result = subprocess.run(["git", "diff", "--name-only", "--cached"], capture_output=True, text=True)

staged_files = result.stdout.strip().split("\n")

if staged_files and any("cadicalc" in file for file in staged_files):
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
    # Run stubgen on all files in the 'cadicalc' module if there are no staged files.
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
