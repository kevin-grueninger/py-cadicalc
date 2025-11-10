#!/usr/bin/env python3
"""Display coverage report grouped by module/package."""

import sys
from collections import defaultdict
from pathlib import Path

try:
    from coverage import Coverage
except ImportError:
    print("Error: coverage package not found. Install with: pip install coverage")
    sys.exit(1)


def get_module_name(file_path: str) -> str:
    """Extract module name from file path."""
    # Remove .py extension and convert path separators to dots
    path = Path(file_path)

    # Find the package root (cadicalc)
    parts = path.parts
    try:
        cadicalc_index = parts.index("cadicalc")
        module_parts = parts[cadicalc_index:]

        # Remove .py extension from last part
        if module_parts[-1].endswith(".py"):
            module_parts = module_parts[:-1] + (module_parts[-1][:-3],)

        # For __init__.py, use parent module name
        if module_parts[-1] == "__init__":
            module_parts = module_parts[:-1]

        # Join parts
        if len(module_parts) > 1:
            return ".".join(module_parts[:-1])  # Package level
        return module_parts[0]  # Top level
    except (ValueError, IndexError):
        return "other"


def main():
    """Generate module-level coverage report."""
    # Load coverage data
    cov = Coverage()
    cov.load()

    # Get analysis for all files
    modules = defaultdict(lambda: {"stmts": 0, "miss": 0, "branch": 0, "brpart": 0, "files": []})

    for file_path in cov.get_data().measured_files():
        try:
            # Use coverage report to get the data
            analysis = cov.analysis2(file_path)
            executed_lines = set(analysis[1])
            missing_lines = set(analysis[3])

            # Get total statements
            total_stmts = len(executed_lines) + len(missing_lines)
            missed_stmts = len(missing_lines)

            # Try to get branch coverage
            branches = 0
            branch_partial = 0
            if hasattr(cov, "_analyze"):
                try:
                    file_data = cov._get_file_reporter(file_path)
                    analysis_result = cov._analyze(file_data)
                    branches = analysis_result.numbers.n_branches
                    branch_partial = analysis_result.numbers.n_partial_branches
                except Exception:
                    pass

            module_name = get_module_name(file_path)

            modules[module_name]["stmts"] += total_stmts
            modules[module_name]["miss"] += missed_stmts
            modules[module_name]["branch"] += branches
            modules[module_name]["brpart"] += branch_partial
            modules[module_name]["files"].append(Path(file_path).name)

        except Exception as e:
            print(f"Warning: Could not analyze {file_path}: {e}", file=sys.stderr)
            continue

    # Calculate percentages and sort by module name
    module_data = []
    for module_name, stats in sorted(modules.items()):
        stmts = stats["stmts"]
        miss = stats["miss"]
        branch = stats["branch"]
        brpart = stats["brpart"]

        if stmts > 0:
            stmt_cover = 100.0 * (stmts - miss) / stmts
            if branch > 0:
                branch_cover = 100.0 * (branch - brpart) / branch
                # Combined coverage (weighted average)
                total = stmts + branch
                cover = 100.0 * (stmts - miss + branch - brpart) / total
            else:
                branch_cover = 100.0
                cover = stmt_cover
        else:
            stmt_cover = branch_cover = cover = 0.0

        module_data.append(
            {
                "name": module_name,
                "stmts": stmts,
                "miss": miss,
                "branch": branch,
                "brpart": brpart,
                "cover": cover,
                "files": len(stats["files"]),
            }
        )

    # Print header
    print("\nCoverage by Module")
    print("=" * 85)
    print(
        f"{'Module':<30} {'Files':>6} {'Stmts':>6} {'Miss':>6} {'Branch':>7} {'BrPart':>7} {'Cover':>7}"
    )
    print("-" * 85)

    # Print module rows
    total_stmts = 0
    total_miss = 0
    total_branch = 0
    total_brpart = 0

    for data in sorted(module_data, key=lambda x: x["name"]):
        print(
            f"{data['name']:<30} {data['files']:>6} {data['stmts']:>6} {data['miss']:>6} "
            f"{data['branch']:>7} {data['brpart']:>7} {data['cover']:>6.0f}%"
        )

        total_stmts += data["stmts"]
        total_miss += data["miss"]
        total_branch += data["branch"]
        total_brpart += data["brpart"]

    # Print total
    print("-" * 85)
    if total_stmts > 0:
        if total_branch > 0:
            total_cover = (
                100.0
                * (total_stmts - total_miss + total_branch - total_brpart)
                / (total_stmts + total_branch)
            )
        else:
            total_cover = 100.0 * (total_stmts - total_miss) / total_stmts
    else:
        total_cover = 0.0

    print(
        f"{'TOTAL':<30} {len(modules):>6} {total_stmts:>6} {total_miss:>6} "
        f"{total_branch:>7} {total_brpart:>7} {total_cover:>6.0f}%"
    )
    print("=" * 85)
    print()


if __name__ == "__main__":
    main()
