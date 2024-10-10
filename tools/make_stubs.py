"""This script generates stub files for the 'cadicalc' module."""

import subprocess
import sys


def is_in_cadicalc_module(file_path: str) -> bool:
    """Check if the file is in the 'cadicalc' module."""
    return "cadicalc" in file_path


def main(files: list[str]) -> None:
    """Generate stub files for the given files."""
    for file in files:
        print("Generating stubs for", file)  # noqa: T201
        if is_in_cadicalc_module(file):
            subprocess.run(
                [
                    "stubgen",
                    "-m",
                    file,
                    "--ignore-errors",
                    "--include-docstrings",
                    "--no-analysis",
                    "-o",
                    "stubs/",
                ]
            )
        else:
            print(f"Skipping {file}: Not in 'cadicalc' module")  # noqa: T201


if __name__ == "__main__":
    if len(sys.argv) < 2:
        print("Usage: python make_stubs.py <file1> <file2> ...")  # noqa: T201
        sys.exit(1)

    files = sys.argv[1:]
    main(files)
