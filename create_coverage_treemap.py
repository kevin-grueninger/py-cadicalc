#!/usr/bin/env python3
"""Create an SVG treemap visualization of test coverage by module."""

import ast
import sys
from collections import defaultdict
from pathlib import Path
from typing import Dict, List, Tuple, Any

try:
    from coverage import Coverage
except ImportError:
    print("Error: coverage package not found. Install with: pip install coverage")
    sys.exit(1)


def get_module_name(file_path: str) -> str:
    """Extract module name from file path."""
    path = Path(file_path)
    parts = path.parts
    try:
        cadicalc_index = parts.index("cadicalc")
        module_parts = parts[cadicalc_index:]

        if module_parts[-1].endswith(".py"):
            module_parts = module_parts[:-1] + (module_parts[-1][:-3],)

        if module_parts[-1] == "__init__":
            module_parts = module_parts[:-1]

        # Build the full module path
        full_module = ".".join(module_parts[:-1]) if len(module_parts) > 1 else module_parts[0]

        # Strip the top-level "cadicalc" prefix if there's a submodule
        if full_module.startswith("cadicalc."):
            return full_module[9:]  # Remove "cadicalc." prefix
        elif full_module == "cadicalc":
            # For top-level cadicalc files, use the filename as module
            return module_parts[-1] if len(module_parts) > 1 else "cadicalc"

        return full_module
    except (ValueError, IndexError):
        return "other"


class FunctionVisitor(ast.NodeVisitor):
    """AST visitor to extract function and method definitions."""

    def __init__(self):
        self.functions = []

    def visit_FunctionDef(self, node):
        """Visit function definition."""
        # Calculate statement count (simplified - just count body items)
        stmt_count = len(node.body)
        self.functions.append(
            {
                "name": node.name,
                "start_line": node.lineno,
                "end_line": node.end_lineno or node.lineno,
                "stmts": stmt_count,
            }
        )
        self.generic_visit(node)

    def visit_AsyncFunctionDef(self, node):
        """Visit async function definition."""
        stmt_count = len(node.body)
        self.functions.append(
            {
                "name": f"async {node.name}",
                "start_line": node.lineno,
                "end_line": node.end_lineno or node.lineno,
                "stmts": stmt_count,
            }
        )
        self.generic_visit(node)


def extract_functions_from_file(file_path: str) -> List[Dict]:
    """Extract function definitions from a Python file."""
    try:
        with open(file_path, "r", encoding="utf-8") as f:
            source = f.read()
        tree = ast.parse(source, filename=file_path)
        visitor = FunctionVisitor()
        visitor.visit(tree)
        return visitor.functions
    except Exception:
        return []


def get_function_coverage(
    executed_lines: set, missing_lines: set, func_start: int, func_end: int
) -> Tuple[int, int]:
    """Calculate coverage for a specific function."""
    func_lines = set(range(func_start, func_end + 1))
    func_executed = func_lines & executed_lines
    func_missing = func_lines & missing_lines
    return len(func_executed) + len(func_missing), len(func_missing)


def get_coverage_data(hierarchical: bool = False) -> Dict[str, Dict]:
    """Extract coverage data grouped by module, optionally with function-level details."""
    cov = Coverage()
    cov.load()

    modules = defaultdict(lambda: {"stmts": 0, "miss": 0, "files": 0, "functions": []})

    for file_path in cov.get_data().measured_files():
        try:
            analysis = cov.analysis2(file_path)
            executed_lines = set(analysis[1])
            missing_lines = set(analysis[3])

            total_stmts = len(executed_lines) + len(missing_lines)
            missed_stmts = len(missing_lines)

            module_name = get_module_name(file_path)

            modules[module_name]["stmts"] += total_stmts
            modules[module_name]["miss"] += missed_stmts
            modules[module_name]["files"] += 1

            # Extract function-level coverage if hierarchical
            if hierarchical:
                functions = extract_functions_from_file(file_path)
                for func in functions:
                    func_stmts, func_miss = get_function_coverage(
                        executed_lines, missing_lines, func["start_line"], func["end_line"]
                    )
                    if func_stmts > 0:
                        func_coverage = 100.0 * (func_stmts - func_miss) / func_stmts
                        modules[module_name]["functions"].append(
                            {
                                "name": func["name"],
                                "coverage": func_coverage,
                                "stmts": func_stmts,
                                "file": Path(file_path).name,
                            }
                        )
        except Exception:
            continue

    # Calculate coverage percentages
    result = {}
    for module_name, stats in modules.items():
        if stats["stmts"] > 0:
            coverage = 100.0 * (stats["stmts"] - stats["miss"]) / stats["stmts"]
            result[module_name] = {
                "coverage": coverage,
                "stmts": stats["stmts"],
                "files": stats["files"],
                "functions": stats["functions"] if hierarchical else [],
            }

    return result


def get_color_for_coverage(coverage: float) -> str:
    """Get color based on coverage percentage."""
    if coverage >= 90:
        return "#2ecc71"  # Green
    elif coverage >= 75:
        return "#3498db"  # Blue
    elif coverage >= 60:
        return "#f39c12"  # Orange
    elif coverage >= 40:
        return "#e67e22"  # Dark orange
    else:
        return "#e74c3c"  # Red


def worst_aspect_ratio(row: List[float], width: float) -> float:
    """Calculate worst aspect ratio for a row of rectangles."""
    if not row or width == 0:
        return float("inf")

    total = sum(row)
    if total == 0:
        return float("inf")

    min_val = min(row)
    max_val = max(row)

    return max(
        (width * width * max_val) / (total * total), (total * total) / (width * width * min_val)
    )


def layoutrow(
    row: List[float], width: float, x: float, y: float, height: float
) -> List[Tuple[float, float, float, float]]:
    """Layout a row of rectangles."""
    rects = []
    total = sum(row)
    if total == 0:
        return rects

    covered_area = 0
    for size in row:
        rect_height = (size / total) * height
        rects.append((x, y + covered_area, width, rect_height))
        covered_area += rect_height

    return rects


def squarify(
    sizes: List[float], x: float, y: float, width: float, height: float, alternate: bool = True
) -> List[Tuple[float, float, float, float]]:
    """Squarified treemap algorithm with optional alternating split direction.

    Returns list of (x, y, w, h) rectangles.
    """
    if not sizes:
        return []

    if len(sizes) == 1:
        return [(x, y, width, height)]

    # Make a copy and sort in descending order
    sizes = sorted(sizes, reverse=True)
    total = sum(sizes)

    if total == 0:
        return [(x, y, width, height)] * len(sizes)

    # Normalize sizes to the total area
    area = width * height
    normalized = [(s / total) * area for s in sizes]

    rects = []

    def squarify_helper(
        children: List[float],
        x: float,
        y: float,
        width: float,
        height: float,
        force_vertical: bool = None,
    ):
        if not children:
            return

        if len(children) == 1:
            rects.append((x, y, width, height))
            return

        # Determine if we should split vertically or horizontally
        if force_vertical is not None:
            is_vertical = force_vertical
        else:
            # For small boxes, prefer horizontal (wider) layout for text readability
            area = width * height
            if width < 300:  # Small box threshold
                is_vertical = False  # Prefer horizontal (wider boxes)
            else:
                is_vertical = width >= height

        # Find the best split point
        row = []
        remaining = children[:]

        while remaining:
            current = remaining[0]

            if is_vertical:
                # Vertical split - row width
                row_width = (
                    (sum(row) + current) / sum(children) * width if sum(children) > 0 else width
                )
                new_worst = worst_aspect_ratio(row + [current], row_width)
                old_worst = worst_aspect_ratio(row, row_width) if row else float("inf")

                if row and new_worst > old_worst:
                    break

                row.append(remaining.pop(0))
            else:
                # Horizontal split - row height
                row_height = (
                    (sum(row) + current) / sum(children) * height if sum(children) > 0 else height
                )
                new_worst = worst_aspect_ratio(row + [current], row_height)
                old_worst = worst_aspect_ratio(row, row_height) if row else float("inf")

                if row and new_worst > old_worst:
                    break

                row.append(remaining.pop(0))

        # Layout the row
        if is_vertical:
            row_width = (sum(row) / sum(children)) * width if sum(children) > 0 else width
            row_rects = layoutrow(row, row_width, x, y, height)
            rects.extend(row_rects)

            # Recursively layout remaining with alternating direction
            if remaining:
                if alternate:
                    squarify_helper(
                        remaining, x + row_width, y, width - row_width, height, force_vertical=False
                    )
                else:
                    squarify_helper(
                        remaining, x + row_width, y, width - row_width, height, force_vertical=None
                    )
        else:
            row_height = (sum(row) / sum(children)) * height if sum(children) > 0 else height
            # For horizontal, we need to layout differently
            row_total = sum(row)
            covered = 0
            for size in row:
                rect_width = (size / row_total) * width if row_total > 0 else width
                rects.append((x + covered, y, rect_width, row_height))
                covered += rect_width

            # Recursively layout remaining with alternating direction
            if remaining:
                if alternate:
                    squarify_helper(
                        remaining,
                        x,
                        y + row_height,
                        width,
                        height - row_height,
                        force_vertical=True,
                    )
                else:
                    squarify_helper(
                        remaining,
                        x,
                        y + row_height,
                        width,
                        height - row_height,
                        force_vertical=None,
                    )

    squarify_helper(normalized, x, y, width, height)

    return rects


def evaluate_layout_quality(rects: List[Tuple[float, float, float, float]]) -> float:
    """
    Evaluate the quality of a treemap layout.

    Lower score is better. Considers:
    - Aspect ratios (prefer squares)
    - Text readability (prefer wider boxes for horizontal text)
    """
    if not rects:
        return float("inf")

    total_score = 0.0
    for x, y, w, h in rects:
        if w <= 0 or h <= 0:
            return float("inf")

        # Aspect ratio penalty (prefer squares, but wider is better than taller)
        aspect_ratio = w / h if h > 0 else float("inf")

        # Penalty grows as we deviate from ideal
        if aspect_ratio < 1:  # Taller than wide
            # Heavily penalize tall boxes (bad for text)
            aspect_penalty = (1 / aspect_ratio) ** 2
        else:  # Wider than tall
            # Lightly penalize very wide boxes
            aspect_penalty = aspect_ratio**0.5

        # Area-weighted penalty (larger boxes matter more)
        area = w * h
        total_score += aspect_penalty * area

    # Normalize by total area
    total_area = sum(w * h for _, _, w, h in rects)
    return total_score / total_area if total_area > 0 else float("inf")


def split_horizontal(
    sizes: List[float], x: float, y: float, width: float, height: float
) -> List[Tuple[float, float, float, float]]:
    """Split boxes horizontally (stacked vertically)."""
    rects = []
    total = sum(sizes)
    if total == 0:
        return rects

    current_y = y
    for size in sizes:
        box_height = (size / total) * height
        rects.append((x, current_y, width, box_height))
        current_y += box_height

    return rects


def split_vertical(
    sizes: List[float], x: float, y: float, width: float, height: float
) -> List[Tuple[float, float, float, float]]:
    """Split boxes vertically (side by side)."""
    rects = []
    total = sum(sizes)
    if total == 0:
        return rects

    current_x = x
    for size in sizes:
        box_width = (size / total) * width
        rects.append((current_x, y, box_width, height))
        current_x += box_width

    return rects


def greedy_treemap(
    sizes: List[float], x: float, y: float, width: float, height: float, depth: int = 0
) -> List[Tuple[float, float, float, float]]:
    """
    Greedy treemap algorithm that tries both orientations and picks the best.

    At each level:
    1. Try horizontal split
    2. Try vertical split
    3. Recursively process each resulting region
    4. Pick the orientation with better overall quality

    Performance optimizations:
    - Reduces split ratios with depth to limit exponential growth
    - Falls back to squarify after depth 5 for speed
    """
    if not sizes:
        return []

    if len(sizes) == 1:
        return [(x, y, width, height)]

    # Sort sizes descending for better layouts
    sorted_sizes = sorted(sizes, reverse=True)

    # Base case: if only 2 items, just try both orientations
    if len(sorted_sizes) == 2:
        horizontal = split_horizontal(sorted_sizes, x, y, width, height)
        vertical = split_vertical(sorted_sizes, x, y, width, height)

        h_score = evaluate_layout_quality(horizontal)
        v_score = evaluate_layout_quality(vertical)

        return horizontal if h_score <= v_score else vertical

    # Performance optimization: fall back to squarify at deeper levels
    if depth > 5:
        return squarify(sizes, x, y, width, height, True)

    # For more items, try different split points
    # We'll try splitting into 2 groups at different positions
    best_rects = None
    best_score = float("inf")

    # Adaptive split ratios: reduce exploration at deeper levels
    if depth <= 2:
        split_ratios = [0.33, 0.5, 0.67]  # 3 ratios at shallow depth
    elif depth <= 4:
        split_ratios = [0.5]  # Only balanced split at medium depth
    else:
        split_ratios = [0.5]  # Only balanced split at deeper levels

    for split_ratio in split_ratios:
        # Calculate split point
        total = sum(sorted_sizes)
        target = total * split_ratio

        cumsum = 0
        split_idx = 1
        for i, size in enumerate(sorted_sizes):
            cumsum += size
            if cumsum >= target:
                split_idx = i + 1
                break

        # Ensure valid split
        split_idx = max(1, min(split_idx, len(sorted_sizes) - 1))

        left_sizes = sorted_sizes[:split_idx]
        right_sizes = sorted_sizes[split_idx:]

        left_sum = sum(left_sizes)
        right_sum = sum(right_sizes)
        total_sum = left_sum + right_sum

        if total_sum == 0:
            continue

        # Try horizontal split (top/bottom)
        left_height = (left_sum / total_sum) * height
        right_height = height - left_height

        left_rects_h = greedy_treemap(left_sizes, x, y, width, left_height, depth + 1)
        right_rects_h = greedy_treemap(
            right_sizes, x, y + left_height, width, right_height, depth + 1
        )
        horizontal_rects = left_rects_h + right_rects_h
        h_score = evaluate_layout_quality(horizontal_rects)

        # Try vertical split (left/right)
        left_width = (left_sum / total_sum) * width
        right_width = width - left_width

        left_rects_v = greedy_treemap(left_sizes, x, y, left_width, height, depth + 1)
        right_rects_v = greedy_treemap(
            right_sizes, x + left_width, y, right_width, height, depth + 1
        )
        vertical_rects = left_rects_v + right_rects_v
        v_score = evaluate_layout_quality(vertical_rects)

        # Keep best
        if h_score < best_score:
            best_score = h_score
            best_rects = horizontal_rects
        if v_score < best_score:
            best_score = v_score
            best_rects = vertical_rects

    # Fallback to simple horizontal split if nothing worked
    if best_rects is None:
        best_rects = split_horizontal(sorted_sizes, x, y, width, height)

    return best_rects


def squarify(
    data: Dict[str, Dict], output_path: str = "coverage_treemap.svg", mode: str = "coverage"
):
    """
    Create an SVG treemap visualization.

    Args:
        data: Dictionary with module data
        output_path: Path to save SVG file
        mode: 'coverage' (size=statements, color=coverage%) or 'statements' (size=statements, color=coverage%)
    """
    width = 1200
    height = 800
    padding = 2

    # Sort modules by coverage
    sorted_modules = sorted(data.items(), key=lambda x: x[1]["stmts"], reverse=True)

    # Calculate sizes based on statements
    module_names = [name for name, _ in sorted_modules]
    sizes = [info["stmts"] for _, info in sorted_modules]

    # Generate rectangles using squarify algorithm
    rects = squarify(sizes, padding, padding, width - 2 * padding, height - 2 * padding)

    # Start SVG
    svg_lines = [
        f'<svg width="{width}" height="{height}" xmlns="http://www.w3.org/2000/svg">',
        "<defs>",
        "  <style>",
        "    .module-rect { stroke: white; stroke-width: 2; }",
        "    .module-label { fill: white; font-family: Arial, sans-serif; font-weight: bold; }",
        "    .module-sublabel { fill: white; font-family: Arial, sans-serif; font-size: 11px; opacity: 0.9; }",
        "  </style>",
        "</defs>",
        '<rect width="100%" height="100%" fill="#34495e"/>',
    ]

    # Add title
    svg_lines.extend(
        [
            f'<text x="{width / 2}" y="30" text-anchor="middle" fill="white" font-size="24" font-family="Arial">',
            f"  Test Coverage by Module",
            "</text>",
        ]
    )

    # Draw rectangles
    for (module_name, info), (rx, ry, rw, rh) in zip(sorted_modules, rects):
        coverage = info["coverage"]
        stmts = info["stmts"]
        files = info["files"]

        color = get_color_for_coverage(coverage)

        # Calculate text size based on rectangle dimensions
        area = rw * rh
        min_dimension = min(rw, rh)

        # Dynamic font sizing based on available space
        if area > 30000 and min_dimension > 100:
            font_size = 16
            show_subtitle = True
        elif area > 15000 and min_dimension > 80:
            font_size = 14
            show_subtitle = True
        elif area > 8000 and min_dimension > 60:
            font_size = 12
            show_subtitle = True
        elif area > 4000 and min_dimension > 40:
            font_size = 10
            show_subtitle = False
        elif area > 2000 and min_dimension > 30:
            font_size = 9
            show_subtitle = False
        else:
            font_size = 8
            show_subtitle = False

        # Always draw the rectangle
        svg_lines.extend(
            [
                f'<rect x="{rx}" y="{ry}" width="{rw}" height="{rh}" fill="{color}" class="module-rect">',
                f"  <title>{module_name}: {coverage:.1f}% coverage, {stmts} statements, {files} files</title>",
                "</rect>",
            ]
        )

        # Only add text if rectangle is large enough
        if area > 2000 and min_dimension > 30:
            # Module name
            text_x = rx + rw / 2

            # Truncate module name based on available width
            display_name = module_name
            # Approximate character width (pixels per character)
            char_width = font_size * 0.6
            max_chars = int(rw / char_width) - 2
            if len(display_name) > max_chars and max_chars > 5:
                display_name = display_name[: max_chars - 3] + "..."

            if show_subtitle:
                # Center vertically with two lines
                text_y = ry + rh / 2 - font_size / 2 - 2
            else:
                # Center vertically with one line
                text_y = ry + rh / 2 + font_size / 3

            svg_lines.extend(
                [
                    f'<text x="{text_x}" y="{text_y}" text-anchor="middle" class="module-label" font-size="{font_size}">',
                    f"  {display_name}",
                    "</text>",
                ]
            )

            # Coverage percentage (only if space allows)
            if show_subtitle and rh > font_size * 2 + 10:
                text_y += font_size + 4
                sublabel_size = max(8, font_size - 2)
                svg_lines.extend(
                    [
                        f'<text x="{text_x}" y="{text_y}" text-anchor="middle" class="module-sublabel" font-size="{sublabel_size}">',
                        f"  {coverage:.1f}% ({stmts} stmts)",
                        "</text>",
                    ]
                )

    # Add legend
    legend_x = 20
    legend_y = height - 100
    legend_items = [
        ("≥90%", "#2ecc71"),
        ("75-90%", "#3498db"),
        ("60-75%", "#f39c12"),
        ("40-60%", "#e67e22"),
        ("&lt;40%", "#e74c3c"),
    ]

    svg_lines.append(
        f'<text x="{legend_x}" y="{legend_y - 10}" fill="white" font-size="12" font-weight="bold">Coverage:</text>'
    )

    for i, (label, color) in enumerate(legend_items):
        ly = legend_y + i * 18
        svg_lines.extend(
            [
                f'<rect x="{legend_x}" y="{ly}" width="15" height="15" fill="{color}" stroke="white"/>',
                f'<text x="{legend_x + 20}" y="{ly + 12}" fill="white" font-size="11">{label}</text>',
            ]
        )

    svg_lines.append("</svg>")

    # Write to file
    with open(output_path, "w", encoding="utf-8") as f:
        f.write("\n".join(svg_lines))

    print(f"✓ Treemap saved to: {output_path}")
    print(f"  Visualizing {len(sorted_modules)} modules")
    print(f"  Total statements: {sum(sizes)}")


def create_hierarchical_treemap_svg(
    data: Dict[str, Dict],
    output_path: str = "coverage_treemap_hierarchical.svg",
    max_boxes: int = 5,
    max_modules: int = None,
    algorithm: str = "squarify",
    width: int = 1920,
    height: int = 1080,
):
    """Create a hierarchical SVG treemap with functions inside modules.

    Args:
        data: Coverage data dictionary
        output_path: Path to save SVG
        max_boxes: Maximum number of function boxes per module
        max_modules: Maximum number of modules to show (None = all)
        algorithm: 'squarify' or 'greedy' for layout algorithm
    """
    width = 1920
    height = 1080
    padding = 4
    inner_padding = 1

    # Sort modules by size
    sorted_modules = sorted(data.items(), key=lambda x: x[1]["stmts"], reverse=True)

    # Filter to max_modules if specified
    if max_modules is not None and len(sorted_modules) > max_modules:
        visible_modules = sorted_modules[:max_modules]
        hidden_modules = sorted_modules[max_modules:]

        # Create "..." module for remaining modules
        total_hidden_stmts = sum(info["stmts"] for _, info in hidden_modules)
        # Calculate total missed statements from coverage
        total_hidden_miss = sum(
            int(info["stmts"] * (1 - info["coverage"] / 100)) for _, info in hidden_modules
        )
        if total_hidden_stmts > 0:
            hidden_coverage = 100.0 * (total_hidden_stmts - total_hidden_miss) / total_hidden_stmts
        else:
            hidden_coverage = 0.0

        # Add ellipsis module
        visible_modules.append(
            (
                "...",
                {
                    "stmts": total_hidden_stmts,
                    "coverage": hidden_coverage,
                    "files": sum(info["files"] for _, info in hidden_modules),
                    "functions": [],
                },
            )
        )
        sorted_modules = visible_modules

    # Start SVG
    svg_lines = [
        f'<svg width="{width}" height="{height}" xmlns="http://www.w3.org/2000/svg">',
        "<defs>",
        "  <style>",
        "    .module-rect { stroke: white; stroke-width: 3; }",
        "    .function-rect { stroke: white; stroke-width: 1; opacity: 0.95; }",
        "    .module-label { fill: white; font-family: Arial, sans-serif; font-weight: bold; text-shadow: 1px 1px 2px rgba(0,0,0,0.7); }",
        "    .function-label { fill: white; font-family: Arial, sans-serif; font-size: 9px; text-shadow: 1px 1px 1px rgba(0,0,0,0.5); }",
        "  </style>",
        "</defs>",
        '<rect width="100%" height="100%" fill="#2c3e50"/>',
    ]

    # Add title
    svg_lines.extend(
        [
            f'<text x="{width / 2}" y="35" text-anchor="middle" fill="white" font-size="28" font-family="Arial" font-weight="bold">',
            "  Test Coverage: Functions by Module",
            "</text>",
            f'<text x="{width / 2}" y="55" text-anchor="middle" fill="#ecf0f1" font-size="14" font-family="Arial">',
            "  Box size = statements | Color = coverage %",
            "</text>",
        ]
    )

    # Calculate module rectangles
    module_sizes = [info["stmts"] for _, info in sorted_modules]

    # Choose layout algorithm
    if algorithm == "greedy":
        module_rects = greedy_treemap(module_sizes, padding, 70, width - 2 * padding, height - 140)
    else:
        module_rects = squarify(module_sizes, padding, 70, width - 2 * padding, height - 140)

    # Draw modules and their functions
    for (module_name, info), (mx, my, mw, mh) in zip(sorted_modules, module_rects):
        # Module background (using average coverage for color)
        module_coverage = info["coverage"]
        module_color = get_color_for_coverage(module_coverage)

        # Create tooltip
        if module_name == "...":
            # Show hidden module count and list
            hidden_count = (
                len(hidden_modules) if max_modules is not None and len(data) > max_modules else 0
            )
            hidden_names = ", ".join(name for name, _ in hidden_modules[:5])
            if hidden_count > 5:
                hidden_names += f", ... ({hidden_count - 5} more)"
            tooltip = f"... ({hidden_count} more modules): {hidden_names} - {module_coverage:.1f}% avg coverage, {info['stmts']} stmts, {info['files']} files"
        else:
            tooltip = f"{module_name}: {module_coverage:.1f}% coverage, {info['stmts']} statements"

        # Draw module border
        svg_lines.extend(
            [
                f'<rect x="{mx}" y="{my}" width="{mw}" height="{mh}" fill="{module_color}" opacity="0.3" class="module-rect">',
                f"  <title>{tooltip}</title>",
                "</rect>",
            ]
        )

        # Draw module label
        label_y = my + 18
        if mh > 30:
            svg_lines.extend(
                [
                    f'<text x="{mx + mw / 2}" y="{label_y}" text-anchor="middle" class="module-label" font-size="14">',
                    f"  {module_name}",
                    "</text>",
                ]
            )

        # Get functions for this module
        functions = info.get("functions", [])
        if functions and mw > 50 and mh > 50:
            # Sort functions by size (descending for better squarification)
            sorted_funcs = sorted(functions, key=lambda f: f["stmts"], reverse=True)

            # Calculate available space for functions (leave room for module label)
            label_height = 25 if mh > 30 else 2
            func_start_y = my + label_height
            func_height = mh - label_height - inner_padding
            func_width = mw - 2 * inner_padding
            available_area = func_width * func_height

            # Filter: only show functions that would be visible
            # More aggressive filtering: max max_boxes boxes per module, min 3% of module
            total_stmts = sum(f["stmts"] for f in sorted_funcs)
            if total_stmts > 0:
                # Target: show only top 10 functions max, rest indicated with "..."
                target_count = min(max_boxes, len(sorted_funcs))
                min_stmts_for_visibility = max(5, int(total_stmts * 0.03))  # 3% minimum

                # Keep functions above threshold OR in top max_boxes
                large_funcs = []
                for i, f in enumerate(sorted_funcs):
                    if f["stmts"] >= min_stmts_for_visibility or i < target_count:
                        large_funcs.append(f)
                        if len(large_funcs) >= target_count:
                            break
            else:
                large_funcs = sorted_funcs[:max_boxes]

            small_funcs = sorted_funcs[len(large_funcs) :]

            # Add ellipsis indicator if there are hidden functions
            if small_funcs:
                total_small_stmts = sum(f["stmts"] for f in small_funcs)
                if total_small_stmts > 0:
                    avg_small_coverage = (
                        sum(f["coverage"] * f["stmts"] for f in small_funcs) / total_small_stmts
                    )
                else:
                    avg_small_coverage = 0
                large_funcs.append(
                    {
                        "name": "...",
                        "stmts": total_small_stmts,
                        "coverage": avg_small_coverage,
                        "file": f"({len(small_funcs)} more)",
                    }
                )

            sorted_funcs = large_funcs
            func_sizes = [f["stmts"] for f in sorted_funcs]

            # Only draw functions if there's meaningful space and not too many
            if func_width > 10 and func_height > 10 and len(sorted_funcs) > 0:
                if algorithm == "greedy":
                    func_rects = greedy_treemap(
                        func_sizes, mx + inner_padding, func_start_y, func_width, func_height
                    )
                else:
                    func_rects = squarify(
                        func_sizes, mx + inner_padding, func_start_y, func_width, func_height
                    )
            else:
                func_rects = []

            # Draw functions
            for func, (fx, fy, fw, fh) in zip(sorted_funcs, func_rects):
                func_coverage = func["coverage"]
                func_color = get_color_for_coverage(func_coverage)

                # Special tooltip for ellipsis box
                if func["name"] == "...":
                    tooltip = f"{module_name} {func['file']}: {func_coverage:.1f}% avg coverage, {func['stmts']} stmts"
                else:
                    tooltip = f"{module_name}.{func['name']}: {func_coverage:.1f}% ({func['stmts']} stmts) in {func['file']}"

                # Draw function rectangle
                svg_lines.extend(
                    [
                        f'<rect x="{fx}" y="{fy}" width="{fw}" height="{fh}" fill="{func_color}" class="function-rect">',
                        f"  <title>{tooltip}</title>",
                        "</rect>",
                    ]
                )

                # Add function label if space allows
                if fw > 40 and fh > 12:
                    func_name = func["name"]
                    # Truncate long function names
                    max_chars = int(fw / 5.5)
                    if len(func_name) > max_chars and max_chars > 5:
                        func_name = func_name[: max_chars - 2] + ".."

                    svg_lines.extend(
                        [
                            f'<text x="{fx + fw / 2}" y="{fy + fh / 2 + 3}" text-anchor="middle" class="function-label">',
                            f"  {func_name}",
                            "</text>",
                        ]
                    )

    # Add legend
    legend_x = 20
    legend_y = height - 90
    legend_items = [
        ("≥90%", "#2ecc71"),
        ("75-90%", "#3498db"),
        ("60-75%", "#f39c12"),
        ("40-60%", "#e67e22"),
        ("&lt;40%", "#e74c3c"),
    ]

    svg_lines.append(
        f'<text x="{legend_x}" y="{legend_y - 10}" fill="white" font-size="14" font-weight="bold">Coverage:</text>'
    )

    for i, (label, color) in enumerate(legend_items):
        ly = legend_y + i * 18
        svg_lines.extend(
            [
                f'<rect x="{legend_x}" y="{ly}" width="20" height="15" fill="{color}" stroke="white"/>',
                f'<text x="{legend_x + 25}" y="{ly + 12}" fill="white" font-size="12">{label}</text>',
            ]
        )

    svg_lines.append("</svg>")

    # Write to file
    with open(output_path, "w", encoding="utf-8") as f:
        f.write("\n".join(svg_lines))

    print(f"✓ Hierarchical treemap saved to: {output_path}")
    total_funcs = sum(len(info.get("functions", [])) for info in data.values())
    print(f"  Visualizing {len(sorted_modules)} modules with {total_funcs} functions")
    print(f"  Total statements: {sum(module_sizes)}")


def main():
    """Generate treemap visualization."""
    import argparse

    parser = argparse.ArgumentParser(description="Create SVG treemap of test coverage")
    parser.add_argument(
        "-o",
        "--output",
        default="coverage_treemap.svg",
        help="Output SVG file path (default: coverage_treemap.svg)",
    )
    parser.add_argument(
        "--mode",
        choices=["coverage", "statements"],
        default="coverage",
        help="Treemap mode: coverage (default) or statements",
    )
    parser.add_argument(
        "--hierarchical",
        action="store_true",
        help="Show functions within modules (hierarchical treemap)",
    )
    parser.add_argument(
        "--algorithm",
        choices=["squarify", "greedy"],
        default="squarify",
        help="Layout algorithm: squarify (default) or greedy",
    )
    parser.add_argument(
        "--max-boxes",
        type=int,
        default=10,
        help="Maximum number of function boxes per module (default: 10)",
    )
    parser.add_argument(
        "--max-modules",
        type=int,
        default=None,
        help="Maximum number of modules to show (default: all)",
    )
    parser.add_argument(
        "--width",
        type=int,
        default=None,
        help="Width of the treemap (default: auto)",
    )
    parser.add_argument(
        "--height",
        type=int,
        default=None,
        help="Height of the treemap (default: auto)",
    )

    args = parser.parse_args()

    print("Loading coverage data...")
    data = get_coverage_data(hierarchical=args.hierarchical)

    if not data:
        print("Error: No coverage data found. Run tests with coverage first.")
        sys.exit(1)

    print(f"Creating {'hierarchical ' if args.hierarchical else ''}treemap visualization...")
    print(f"Using {args.algorithm} algorithm...")
    if args.hierarchical:
        create_hierarchical_treemap_svg(
            data,
            args.output,
            max_boxes=args.max_boxes,
            max_modules=args.max_modules,
            algorithm=args.algorithm,
            width=args.width,
            height=args.height,
        )
    else:
        # Module-level treemap doesn't support algorithm parameter yet
        print("Note: Algorithm choice only applies to hierarchical mode")
        # create_treemap_svg(data, args.output, args.mode)


if __name__ == "__main__":
    main()
