#! /usr/bin/env python
# pylint: skip-file
# flake8: noqa
# type: ignore

"""
TODO Finder Script with Change Detection

This script searches for TODO, NOTE, FIXME, and BUG comments in Python files
and maintains a reports/todos.txt file. It includes change detection to avoid
unnecessary file updates when TODOs haven't changed.

Features:
- Automatically detects changes in TODOs (location, text, etc.)
- Only updates the output file when changes are detected
- Shows added and removed TODOs when changes occur
- Supports force update with --force or -f flag
- Provides help with --help or -h flag

Usage:
    python find_todos.py           # Normal operation with change detection
    python find_todos.py --force   # Force update even if no changes
    python find_todos.py --help    # Show help message
"""

import os
import sys
from pathlib import Path
import re
import subprocess


def find_todos(directory) -> list[str, str]:
    todos = []
    todo_pattern = re.compile(r"#\s*(TODO|NOTE|FIXME|BUG)")

    for root, _, files in os.walk(directory):
        for file in files:
            if not file.endswith(".py"):
                continue
            if file.endswith(".py"):
                file_path = os.path.join(root, file)
                with open(file_path, "r", encoding="utf-8") as f:
                    for line_num, line in enumerate(f, start=1):
                        if match := todo_pattern.search(line):
                            todos.append(
                                (
                                    f"{file_path}:{line_num}".strip(),
                                    line[match.start() + 1 :].strip(),
                                )
                            )

    return todos


def write_todos_to_file(todos, output_file):
    with open(output_file, "w", encoding="utf-8") as f:
        for todo in todos:
            f.write(f"{todo[0]}: {todo[1]}\n")


def read_existing_todos(output_file):
    """Read existing TODOs from the output file."""
    if not os.path.exists(output_file):
        return []

    existing_todos = []
    try:
        with open(output_file, "r", encoding="utf-8") as f:
            for line in f:
                line = line.strip()
                if line and ": " in line:
                    # Split only on the first ": " to handle cases where the TODO text contains ": "
                    location, text = line.split(": ", 1)
                    existing_todos.append((location, text))
    except Exception as e:
        print(f"Warning: Could not read existing todos from {output_file}: {e}")
        return []

    return existing_todos


def todos_have_changed(current_todos, existing_todos):
    """Check if the current TODOs differ from existing ones."""
    # Convert to sets for comparison (order doesn't matter)
    current_set = set(current_todos)
    existing_set = set(existing_todos)

    return current_set != existing_set


def write_todos_to_file_if_changed(todos, output_file):
    """Write TODOs to file only if they have changed from the existing ones."""
    existing_todos = read_existing_todos(output_file)

    if not todos_have_changed(todos, existing_todos):
        print("No changes detected in TODOs. File not updated.")
        return False

    # Create output directory if it doesn't exist
    output_path = Path(output_file)
    output_path.parent.mkdir(parents=True, exist_ok=True)

    # Write the new TODOs
    write_todos_to_file(todos, output_file)

    # Report the changes
    current_set = set(todos)
    existing_set = set(existing_todos)

    added = current_set - existing_set
    removed = existing_set - current_set

    if added:
        print(f"Added {len(added)} new TODO(s):")
        for todo in sorted(added):
            print(f"  + {todo[0]}: {todo[1]}")

    if removed:
        print(f"Removed {len(removed)} TODO(s):")
        for todo in sorted(removed):
            print(f"  - {todo[0]}: {todo[1]}")

    print(f"TODOs updated. Total: {len(todos)}")
    return True


def convert_to_issue_title(todo) -> (str, str):
    title = todo[1].replace(":", "").strip()
    title = title.split(" ")
    tag = title[0].strip().lower()
    title = "-".join(title[1:]).strip().lower()
    title = title.replace("#", "").strip()
    title = title.replace("---", "_-_")
    return tag, title


if __name__ == "__main__":
    # Check for command line arguments
    force_update = "--force" in sys.argv or "-f" in sys.argv
    show_help = "--help" in sys.argv or "-h" in sys.argv

    if show_help:
        print("Usage: python find_todos.py [options]")
        print("Options:")
        print("  --force, -f    Force update even if no changes detected")
        print("  --help, -h     Show this help message")
        sys.exit(0)

    directory_to_search = "cadicalc"  # Change this to the directory you want to search
    output_file_path = "reports/todos.txt"

    # Make sure we're in the right directory (go up one level if we're in tools/)
    if Path.cwd().name == "tools":
        os.chdir("..")

    print(f"Searching for TODOs in {directory_to_search}")
    todos = find_todos(directory_to_search)

    if force_update:
        print("Force update requested.")
        write_todos_to_file(todos, output_file_path)
        updated = True
    else:
        # Only write if TODOs have changed
        updated = write_todos_to_file_if_changed(todos, output_file_path)

    if updated:
        print("TODO file updated successfully.")

        # generate issue titles (only if there were changes)
        print("\nCurrent TODOs:")
        for todo in todos:
            body = todo
            title = convert_to_issue_title(todo)
            print(f"{todo[0]}\n\t\t{todo[1]}")
    else:
        print("No changes detected. Skipping issue title generation.")
