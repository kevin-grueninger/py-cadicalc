#!/usr/bin/env python3
"""Create architectural comparison diagrams showing current vs proposed structure."""

from pathlib import Path

import graphviz


def create_current_architecture():
    """Create diagram showing current architecture with issues highlighted."""
    dot = graphviz.Digraph(comment="Current Architecture - Issues Highlighted")
    dot.attr(rankdir="TB", bgcolor="white", fontname="Arial", size="16,20")
    dot.attr("node", shape="box", style="filled", fontname="Arial")
    dot.attr("edge", fontname="Arial")

    # Core utilities (stable)
    with dot.subgraph(name="cluster_stable") as c:
        c.attr(
            label="Stable Core Utilities", style="filled", fillcolor="#E8F5E8", fontweight="bold"
        )
        c.node("util", "util\\n(12 elements)", fillcolor="#90EE90")
        c.node("config", "config\\n(3 elements)", fillcolor="#90EE90")
        c.node("resource", "resource\\n(9 elements)", fillcolor="#90EE90")
        c.node("file", "file\\n(10 elements)", fillcolor="#90EE90")

    # Empty interface packages (problematic)
    with dot.subgraph(name="cluster_empty") as c:
        c.attr(
            label="Empty Interface Packages (D=1.0 - Bad)",
            style="filled",
            fillcolor="#FFE6E6",
            fontweight="bold",
        )
        c.node("gui_pkg", "cadicalc.gui\\n(0 elements)", fillcolor="#FF6B6B")
        c.node("parsers_pkg", "cadicalc.parsers\\n(0 elements)", fillcolor="#FF6B6B")
        c.node("patient_pkg", "cadicalc.patient\\n(0 elements)", fillcolor="#FF6B6B")
        c.node("score_pkg", "cadicalc.score\\n(0 elements)", fillcolor="#FF6B6B")
        c.node("viz_pkg", "cadicalc.visualization\\n(0 elements)", fillcolor="#FF6B6B")

    # Unstable packages (high instability)
    with dot.subgraph(name="cluster_unstable") as c:
        c.attr(
            label="Unstable Packages (I=1.0 - High Risk)",
            style="filled",
            fillcolor="#FFF3CD",
            fontweight="bold",
        )
        c.node("parser_def", "parsers.parser_definitions\\n(13 elements)", fillcolor="#FFD93D")
        c.node("score_imp", "score.importer\\n(4 elements)", fillcolor="#FFD93D")

    # Deep implementation packages
    with dot.subgraph(name="cluster_deep") as c:
        c.attr(
            label="Deep Implementation Packages",
            style="filled",
            fillcolor="#E6F3FF",
            fontweight="bold",
        )
        c.node("gui_models", "gui.models\\n(6 elements)", fillcolor="#87CEEB")
        c.node("gui_scores", "gui.scores\\n(4 elements)", fillcolor="#87CEEB")
        c.node("patient_core", "patient.core\\n(1 element)", fillcolor="#87CEEB")
        c.node("score_core", "score.core\\n(5 elements)", fillcolor="#87CEEB")
        c.node("viz_score", "visualization.score_visualizer\\n(2 elements)", fillcolor="#87CEEB")

    # Dependencies (problematic)
    dot.edge("parser_def", "parsers_pkg", color="red", penwidth="2", label="Unstable→Interface")
    dot.edge("score_imp", "parsers_pkg", color="red", penwidth="2", label="Cross-domain dependency")

    return dot


def create_proposed_architecture():
    """Create diagram showing proposed architecture improvements."""
    dot = graphviz.Digraph(comment="Proposed Architecture - Improved Structure")
    dot.attr(rankdir="TB", bgcolor="white", fontname="Arial", size="16,20")
    dot.attr("node", shape="box", style="filled", fontname="Arial")
    dot.attr("edge", fontname="Arial")

    # Abstraction layer (new)
    with dot.subgraph(name="cluster_interfaces") as c:
        c.attr(
            label="Abstract Interfaces (New)",
            style="filled",
            fillcolor="#F0E68C",
            fontweight="bold",
        )
        c.node("idata_processor", "IDataProcessor\\nInterface", fillcolor="#FFD700")
        c.node("iconfig_mgr", "IConfigurationManager\\nInterface", fillcolor="#FFD700")
        c.node("ibridge", "IBridgeComponent\\nInterface", fillcolor="#FFD700")

    # Core utilities (reorganized)
    with dot.subgraph(name="cluster_core") as c:
        c.attr(label="Core Business Logic", style="filled", fillcolor="#E8F5E8", fontweight="bold")
        c.node("models", "cadicalc.models\\n(Shared data models)", fillcolor="#90EE90")
        c.node("core", "cadicalc.core\\n(Business logic)", fillcolor="#90EE90")
        c.node("utilities", "cadicalc.utilities\\n(Domain utilities)", fillcolor="#90EE90")

    # Application layer (consolidated)
    with dot.subgraph(name="cluster_app") as c:
        c.attr(label="Application Layer", style="filled", fillcolor="#E6F3FF", fontweight="bold")
        c.node("gui", "cadicalc.gui\\n(GUI components)", fillcolor="#87CEEB")
        c.node("parsers", "cadicalc.parsers\\n(Parser implementations)", fillcolor="#87CEEB")
        c.node("patient", "cadicalc.patient\\n(Patient management)", fillcolor="#87CEEB")
        c.node("scoring", "cadicalc.scoring\\n(Score calculation)", fillcolor="#87CEEB")
        c.node("visualization", "cadicalc.visualization\\n(Visualization)", fillcolor="#87CEEB")

    # Plugin system (new)
    with dot.subgraph(name="cluster_plugins") as c:
        c.attr(label="Plugin System (New)", style="filled", fillcolor="#E6E6FA", fontweight="bold")
        c.node("plugin_mgr", "PluginManager\\n(Registration & discovery)", fillcolor="#DDA0DD")
        c.node("extensions", "cadicalc.extensions\\n(Custom plugins)", fillcolor="#DDA0DD")

    # Proper dependencies
    dot.edge("gui", "ibridge", style="dashed", label="implements")
    dot.edge("parsers", "idata_processor", style="dashed", label="implements")
    dot.edge("scoring", "idata_processor", style="dashed", label="implements")

    dot.edge("gui", "models", label="uses")
    dot.edge("parsers", "core", label="uses")
    dot.edge("scoring", "models", label="uses")

    dot.edge("plugin_mgr", "idata_processor", style="dotted", label="registers")
    dot.edge("extensions", "plugin_mgr", label="extends")

    return dot


def create_refactoring_strategy():
    """Create diagram showing refactoring phases."""
    dot = graphviz.Digraph(comment="Refactoring Strategy")
    dot.attr(rankdir="LR", bgcolor="white", fontname="Arial")
    dot.attr("node", shape="ellipse", style="filled", fontname="Arial")
    dot.attr("edge", fontname="Arial")

    # Phases
    dot.node("phase1", "Phase 1\\nInterface\\nDefinition\\n(Low Risk)", fillcolor="#90EE90")
    dot.node("phase2", "Phase 2\\nPackage\\nRestructuring\\n(Medium Risk)", fillcolor="#FFD93D")
    dot.node("phase3", "Phase 3\\nDependency\\nInversion\\n(High Risk)", fillcolor="#FF6B6B")
    dot.node("phase4", "Phase 4\\nGeneralization\\n(Medium Risk)", fillcolor="#87CEEB")

    # Benefits
    dot.node("benefit1", "Clear\\nArchitecture", shape="box", fillcolor="#E0FFE0")
    dot.node("benefit2", "Reduced\\nCoupling", shape="box", fillcolor="#E0FFE0")
    dot.node("benefit3", "Better\\nTestability", shape="box", fillcolor="#E0FFE0")
    dot.node("benefit4", "Plugin\\nSupport", shape="box", fillcolor="#E0FFE0")

    # Flow
    dot.edge("phase1", "phase2", label="enables")
    dot.edge("phase2", "phase3", label="enables")
    dot.edge("phase3", "phase4", label="enables")

    # Outcomes
    dot.edge("phase1", "benefit1")
    dot.edge("phase2", "benefit2")
    dot.edge("phase3", "benefit3")
    dot.edge("phase4", "benefit4")

    return dot


def main():
    """Generate all architectural diagrams."""
    output_dir = Path("docs")
    output_dir.mkdir(exist_ok=True)

    # Generate diagrams
    diagrams = [
        ("current_architecture", create_current_architecture()),
        ("proposed_architecture", create_proposed_architecture()),
        ("refactoring_strategy", create_refactoring_strategy()),
    ]

    for name, diagram in diagrams:
        # Save as DOT
        dot_path = output_dir / f"{name}.dot"
        with open(dot_path, "w", encoding="utf-8") as f:
            f.write(diagram.source)
        print(f"Created: {dot_path}")

        # Try to render as SVG
        try:
            diagram.render(str(output_dir / name), format="svg", cleanup=True)
            print(f"Created: {output_dir / name}.svg")
        except Exception as e:
            print(f"Could not render {name}.svg: {e}")


if __name__ == "__main__":
    main()
