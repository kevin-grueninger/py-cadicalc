#!/usr/bin/env python3
# flake8: noqa: T001
"""Check translation keys usage.

This script searches whether all translation keys in the code
are present for all languages, reporting missing keys with locations.
"""

import json
import multiprocessing
import os
import re
import sys

# ensure project root on path for cadicalc imports
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), "..")))
from cadicalc.translate import Language

TRANSLATION_TABLE_PATH = "resources/data/translation/translation.json"


# Helper function for multiprocessing (must be top-level for Windows pickling)
def _scan_file(path: str, pattern: re.Pattern) -> tuple[str, dict[str, list[int]]]:
    """Scan a file and record line numbers for each found translation key."""
    occurrences: dict[str, list[int]] = {}
    try:
        with open(path, "r", encoding="utf-8", errors="ignore") as fh:
            for idx, line in enumerate(fh, start=1):
                for key in pattern.findall(line):
                    occurrences.setdefault(key, []).append(idx)
    except Exception:
        # skip files that can't be read
        pass
    return path, occurrences


def scan_cadicalc_directory() -> dict[str, list[tuple[str, int]]]:
    """Scan the project for translation keys and record each file and line used."""
    occurrences: dict[str, list[tuple[str, int]]] = {}
    # Match quoted translation keys (e.g., "k_example")
    reg = re.compile(r'["\'](k_\w+)["\']')
    # File extensions to scan for keys
    allowed_exts = {".py", ".qml", ".js", ".ts"}
    # Base directory (project root)
    base_dir = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))

    # Collect all file paths to scan
    file_paths = []
    for root, _dirs, files in os.walk(base_dir):
        for filename in files:
            ext = os.path.splitext(filename)[1]
            if ext in allowed_exts:
                file_paths.append(os.path.join(root, filename))

    # Use multiprocessing to scan files in parallel and collect occurrences
    with multiprocessing.Pool() as pool:
        for path, file_occ in pool.starmap(_scan_file, [(fp, reg) for fp in file_paths]):
            for key, lines in file_occ.items():
                for ln in lines:
                    occurrences.setdefault(key, []).append((path, ln))
    return occurrences


def check_translation_table() -> dict[str, dict]:
    """Check translation table and report missing translations with locations."""
    # Load translation JSON: locale -> {key: text}
    with open(TRANSLATION_TABLE_PATH, "r", encoding="utf-8") as file:
        table = json.load(file)
    valid_langs = [lang.value for lang in Language]
    key_occurrences = scan_cadicalc_directory()
    missing: dict[str, dict] = {}
    # For each key, determine missing locales and attach locations
    for key in sorted(key_occurrences.keys()):
        langs_missing = [lang for lang in valid_langs if key not in table.get(lang, {})]
        if langs_missing:
            missing[key] = {"languages": langs_missing, "locations": key_occurrences[key]}
    return missing


if __name__ == "__main__":
    # Check for missing translations
    missing = check_translation_table()
    if missing:
        for key, info in missing.items():
            # Format location list as file:line pairs
            locs = [f"{path}:{ln}" for path, ln in info["locations"]]
            print(
                f"Missing translation for key '{key}' in languages: {info['languages']}; "
                f"used at {', '.join(locs)}"
            )
    else:
        print("All translation keys are present for all languages.")
    # save the missing translations structure as JSON
    with open("missing_translations.json", "w", encoding="utf-8") as f:
        json.dump(missing, f, indent=2)
