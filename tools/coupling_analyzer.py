#!/usr/bin/env python3
"""Package Coupling Analysis Tool.

Analyzes package coupling, cohesion, and identifies refactoring opportunities.
This extends the project visualizer with detailed coupling metrics.
"""

import argparse
import ast
import importlib.util
import logging
import sys
from collections import defaultdict
from dataclasses import dataclass, field
from enum import Enum
from pathlib import Path
from typing import Dict, List, Optional, Set, Tuple

import graphviz
import networkx as nx

# Add project root to path for imports
PROJECT_ROOT = Path(__file__).parent.parent
sys.path.insert(0, str(PROJECT_ROOT))

try:
    # Test if we can import the package - this validates the path setup
    cadicalc_spec = importlib.util.find_spec("cadicalc")
    if cadicalc_spec is None:
        raise ImportError("cadicalc package not found")
    logging.debug("cadicalc package found successfully")
except ImportError as e:
    logging.error("Error finding cadicalc package: %s", e)
    logging.error("Please ensure you're running this from the project root or tools directory")
    sys.exit(1)


@dataclass
class PackageCouplingMetrics:
    """Metrics for package coupling analysis."""
    name: str
    # Efferent coupling (outgoing dependencies)
    efferent_coupling: int = 0
    # Afferent coupling (incoming dependencies)  
    afferent_coupling: int = 0
    # Internal elements (classes, functions)
    internal_elements: int = 0
    # External dependencies
    external_deps: Set[str] = field(default_factory=set)
    # Internal dependencies within package
    internal_deps: Set[str] = field(default_factory=set)
    # Classes/functions used by other packages
    public_interface: Set[str] = field(default_factory=set)
    # Circular dependency indicators
    circular_deps: Set[str] = field(default_factory=set)
    
    @property
    def instability(self) -> float:
        """Instability metric (I = Ce / (Ca + Ce))."""
        total = self.efferent_coupling + self.afferent_coupling
        return self.efferent_coupling / total if total > 0 else 0.0
    
    @property
    def abstractness(self) -> float:
        """Abstractness - estimated from interface usage."""
        return len(self.public_interface) / max(self.internal_elements, 1)
    
    @property
    def distance_from_main_sequence(self) -> float:
        """Distance from main sequence |A + I - 1|."""
        return abs(self.abstractness + self.instability - 1.0)


class CouplingAnalyzer:
    """Analyzes coupling and cohesion between packages."""

    def __init__(self, package_name: str, project_root: Path):
        self.package_name = package_name
        self.project_root = project_root
        self.package_root = project_root / package_name
        
        # Analysis results
        self.modules: Dict[str, Dict] = {}
        self.packages: Dict[str, PackageCouplingMetrics] = {}
        self.dependency_graph = nx.DiGraph()
        self.circular_dependencies: List[List[str]] = []
        
    def analyze(self) -> None:
        """Perform coupling analysis."""
        logging.info("Starting coupling analysis...")
        self._discover_modules_and_packages()
        self._analyze_dependencies()
        self._calculate_coupling_metrics()
        self._find_circular_dependencies()
        self._identify_refactoring_opportunities()
        logging.info("Coupling analysis complete")

    def _discover_modules_and_packages(self) -> None:
        """Discover modules and group them by packages."""
        logging.info("Discovering modules and packages...")
        
        for py_file in self.package_root.rglob("*.py"):
            if py_file.name.startswith("_") and py_file.name != "__init__.py":
                continue
                
            module_name = self._file_to_module_name(py_file)
            if not module_name or not module_name.startswith(self.package_name):
                continue
            
            # Get package name (e.g., cadicalc.gui from cadicalc.gui.models)
            package_parts = module_name.split('.')
            if len(package_parts) >= 2:
                package_name = '.'.join(package_parts[:2])  # Top-level package
                if len(package_parts) > 2:
                    # For deeper nesting, use first 2-3 levels
                    package_name = '.'.join(package_parts[:3])
            else:
                package_name = module_name
                
            # Initialize package if not exists
            if package_name not in self.packages:
                self.packages[package_name] = PackageCouplingMetrics(package_name)
            
            # Analyze module content
            module_data = self._analyze_module_file(py_file)
            self.modules[module_name] = {
                'package': package_name,
                'path': py_file,
                'data': module_data
            }
            
            # Add to package metrics
            pkg_metrics = self.packages[package_name]
            pkg_metrics.internal_elements += len(module_data.get('classes', []))
            pkg_metrics.internal_elements += len(module_data.get('functions', []))

    def _file_to_module_name(self, py_file: Path) -> Optional[str]:
        """Convert file path to module name."""
        rel_path = py_file.relative_to(self.project_root)
        module_parts = list(rel_path.parts[:-1])
        
        if py_file.name == "__init__.py":
            return ".".join(module_parts) if module_parts else self.package_name
        else:
            module_parts.append(py_file.stem)
            return ".".join(module_parts)

    def _analyze_module_file(self, file_path: Path) -> Dict:
        """Analyze a single module file."""
        try:
            with open(file_path, 'r', encoding='utf-8') as f:
                tree = ast.parse(f.read())
                
            data = {
                'imports': [],
                'classes': [],
                'functions': [],
                'class_methods': defaultdict(list),
                'class_inheritance': defaultdict(list)
            }
            
            self._extract_ast_nodes(tree, data)
            return data
            
        except Exception as e:
            logging.warning("Failed to analyze %s: %s", file_path, e)
            return {}

    def _extract_ast_nodes(self, tree: ast.AST, data: Dict) -> None:
        """Extract relevant AST nodes from parsed tree."""
        for node in ast.walk(tree):
            self._process_ast_node(node, data, tree)

    def _process_ast_node(self, node: ast.AST, data: Dict, tree: ast.AST) -> None:
        """Process individual AST node."""
        if isinstance(node, ast.Import):
            self._process_import(node, data)
        elif isinstance(node, ast.ImportFrom):
            self._process_import_from(node, data)
        elif isinstance(node, ast.ClassDef):
            self._process_class_def(node, data)
        elif isinstance(node, ast.FunctionDef):
            self._process_function_def(node, data, tree)

    def _process_import(self, node: ast.Import, data: Dict) -> None:
        """Process import statement."""
        for alias in node.names:
            data['imports'].append(alias.name)

    def _process_import_from(self, node: ast.ImportFrom, data: Dict) -> None:
        """Process from-import statement."""
        if node.module:
            data['imports'].append(node.module)

    def _process_class_def(self, node: ast.ClassDef, data: Dict) -> None:
        """Process class definition."""
        data['classes'].append(node.name)
        # Get base classes
        for base in node.bases:
            base_name = self._extract_base_name(base)
            if base_name:
                data['class_inheritance'][node.name].append(base_name)
        # Get methods
        for item in node.body:
            if isinstance(item, ast.FunctionDef):
                data['class_methods'][node.name].append(item.name)

    def _extract_base_name(self, base: ast.AST) -> Optional[str]:
        """Extract base class name from AST node."""
        if isinstance(base, ast.Name):
            return base.id
        elif isinstance(base, ast.Attribute):
            return self._get_attribute_name(base)
        return None

    def _process_function_def(self, node: ast.FunctionDef, data: Dict, tree: ast.AST) -> None:
        """Process function definition."""
        # Only add if it's not a class method
        if not any(isinstance(parent, ast.ClassDef) for parent in ast.walk(tree)):
            data['functions'].append(node.name)

    def _get_attribute_name(self, node: ast.Attribute) -> Optional[str]:
        """Extract full attribute name from AST node."""
        if isinstance(node.value, ast.Name):
            return f"{node.value.id}.{node.attr}"
        elif isinstance(node.value, ast.Attribute):
            parent = self._get_attribute_name(node.value)
            return f"{parent}.{node.attr}" if parent else None
        return None

    def _analyze_dependencies(self) -> None:
        """Analyze dependencies between packages."""
        logging.info("Analyzing dependencies...")
        
        for _module_name, module_info in self.modules.items():
            module_package = module_info['package']
            imports = module_info['data'].get('imports', [])
            
            for imported in imports:
                if not imported.startswith(self.package_name):
                    continue
                    
                # Find which package this import belongs to
                imported_package = self._get_package_from_import(imported)
                if imported_package and imported_package != module_package:
                    # This is a cross-package dependency
                    pkg_metrics = self.packages[module_package]
                    pkg_metrics.external_deps.add(imported_package)
                    
                    # Add edge to dependency graph
                    self.dependency_graph.add_edge(module_package, imported_package)

    def _get_package_from_import(self, import_name: str) -> Optional[str]:
        """Determine which package an import belongs to."""
        parts = import_name.split('.')
        if len(parts) >= 2:
            potential_package = '.'.join(parts[:2])
            if potential_package in self.packages:
                return potential_package
            elif len(parts) >= 3:
                potential_package = '.'.join(parts[:3])
                if potential_package in self.packages:
                    return potential_package
        return None

    def _calculate_coupling_metrics(self) -> None:
        """Calculate coupling metrics for each package."""
        logging.info("Calculating coupling metrics...")
        
        for package_name, metrics in self.packages.items():
            # Efferent coupling (outgoing)
            metrics.efferent_coupling = len(metrics.external_deps)
            
            # Afferent coupling (incoming) - count packages that depend on this one
            afferent_deps = [
                pkg for pkg, pkg_metrics in self.packages.items() 
                if package_name in pkg_metrics.external_deps
            ]
            metrics.afferent_coupling = len(afferent_deps)
            
            # Identify public interface (classes/functions used by others)
            self._identify_public_interface(package_name)

    def _identify_public_interface(self, package_name: str) -> None:
        """Identify public interface elements of a package."""
        # This is a simplified heuristic - in practice you'd need more sophisticated analysis
        pkg_modules = [
            (name, data) for name, data in self.modules.items() 
            if data['package'] == package_name
        ]
        
        # Classes and functions that might be part of public interface
        for _module_name, module_info in pkg_modules:
            classes = module_info['data'].get('classes', [])
            functions = module_info['data'].get('functions', [])
            
            # Simple heuristic: non-private elements are potentially public
            public_classes = [c for c in classes if not c.startswith('_')]
            public_functions = [f for f in functions if not f.startswith('_')]
            
            self.packages[package_name].public_interface.update(public_classes)
            self.packages[package_name].public_interface.update(public_functions)

    def _find_circular_dependencies(self) -> None:
        """Find circular dependencies between packages."""
        logging.info("Finding circular dependencies...")
        
        try:
            cycles = list(nx.simple_cycles(self.dependency_graph))
            self.circular_dependencies = cycles
            
            # Mark packages involved in circular dependencies
            for cycle in cycles:
                for package in cycle:
                    if package in self.packages:
                        self.packages[package].circular_deps.update(cycle)
                        
        except Exception as e:
            logging.warning("Error finding cycles: %s", e)

    def _identify_refactoring_opportunities(self) -> None:
        """Identify potential refactoring opportunities."""
        logging.info("Identifying refactoring opportunities...")
        
        for package_name, metrics in self.packages.items():
            # High instability and high afferent coupling = potentially unstable
            if metrics.instability > 0.7 and metrics.afferent_coupling > 3:
                logging.info("High instability package: %s (I=%.2f, Ca=%d)", 
                           package_name, metrics.instability, metrics.afferent_coupling)
            
            # Distance from main sequence
            if metrics.distance_from_main_sequence > 0.5:
                logging.info("Package far from main sequence: %s (D=%.2f)",
                           package_name, metrics.distance_from_main_sequence)


class CouplingVisualizer:
    """Creates visualizations for coupling analysis."""

    def __init__(self, analyzer: CouplingAnalyzer):
        self.analyzer = analyzer

    def create_coupling_overview(self, output_path: Path, format_type: str = 'svg') -> None:
        """Create overview of package coupling."""
        dot = graphviz.Digraph(comment='Package Coupling Overview')
        dot.attr(rankdir='TB', bgcolor='white', fontname='Arial', size='12,16')
        dot.attr('node', shape='box', style='filled', fontname='Arial')
        dot.attr('edge', fontname='Arial')

        # Add nodes for packages with coupling metrics
        for package_name, metrics in self.analyzer.packages.items():
            if package_name == self.analyzer.package_name:
                continue
                
            label = self._create_package_label(package_name, metrics)
            color = self._get_coupling_color(metrics)
            
            dot.node(package_name, label=label, fillcolor=color)

        # Add edges for dependencies
        for source, target in self.analyzer.dependency_graph.edges():
            if source in self.analyzer.packages and target in self.analyzer.packages:
                # Color edges based on coupling strength
                edge_color = '#FF0000' if target in self.analyzer.packages[source].circular_deps else '#666666'
                dot.edge(source, target, color=edge_color)

        self._render_graph(dot, output_path, format_type)

    def create_instability_chart(self, output_path: Path, format_type: str = 'svg') -> None:
        """Create instability vs abstractness chart."""
        dot = graphviz.Digraph(comment='Instability vs Abstractness')
        dot.attr(rankdir='LR', bgcolor='white', fontname='Arial')
        dot.attr('node', shape='circle', style='filled', fontname='Arial')

        # Create zones
        dot.node('stable_concrete', 'Stable\\nConcrete\\n(I=0, A=0)', 
                fillcolor='#90EE90', pos='0,0!')
        dot.node('stable_abstract', 'Stable\\nAbstract\\n(I=0, A=1)', 
                fillcolor='#87CEEB', pos='0,5!')
        dot.node('unstable_concrete', 'Unstable\\nConcrete\\n(I=1, A=0)', 
                fillcolor='#FFB6C1', pos='5,0!')
        dot.node('unstable_abstract', 'Unstable\\nAbstract\\n(I=1, A=1)', 
                fillcolor='#DDA0DD', pos='5,5!')

        # Add packages
        for package_name, metrics in self.analyzer.packages.items():
            if package_name == self.analyzer.package_name:
                continue
                
            x = int(metrics.instability * 5)
            y = int(metrics.abstractness * 5)
            
            label = f"{package_name.split('.')[-1]}\\nI={metrics.instability:.2f}\\nA={metrics.abstractness:.2f}"
            
            dot.node(
                f"pkg_{package_name.replace('.', '_')}", 
                label=label,
                fillcolor=self._get_distance_color(metrics.distance_from_main_sequence),
                pos=f'{x},{y}!'
            )

        self._render_graph(dot, output_path, format_type)

    def create_circular_dependencies_view(self, output_path: Path, format_type: str = 'svg') -> None:
        """Create view highlighting circular dependencies."""
        if not self.analyzer.circular_dependencies:
            logging.info("No circular dependencies found")
            return

        dot = graphviz.Digraph(comment='Circular Dependencies')
        dot.attr(rankdir='TB', bgcolor='white', fontname='Arial')
        dot.attr('node', shape='box', style='filled', fontname='Arial')
        dot.attr('edge', fontname='Arial')

        # Get all packages involved in cycles
        cycle_packages = set()
        for cycle in self.analyzer.circular_dependencies:
            cycle_packages.update(cycle)

        # Add nodes
        for package_name in cycle_packages:
            if package_name in self.analyzer.packages:
                metrics = self.analyzer.packages[package_name]
                label = f"{package_name.split('.')[-1]}\\nCycles: {len(metrics.circular_deps)}"
                dot.node(package_name, label=label, fillcolor='#FFB6C1')

        # Add edges, highlighting cycles
        for cycle in self.analyzer.circular_dependencies:
            for i in range(len(cycle)):
                source = cycle[i]
                target = cycle[(i + 1) % len(cycle)]
                dot.edge(source, target, color='#FF0000', penwidth='2')

        self._render_graph(dot, output_path, format_type)

    def create_refactoring_recommendations(self, output_path: Path, format_type: str = 'svg') -> None:
        """Create visualization with refactoring recommendations."""
        dot = graphviz.Digraph(comment='Refactoring Recommendations')
        dot.attr(rankdir='TB', bgcolor='white', fontname='Arial', size='14,20')
        dot.attr('node', shape='box', style='filled', fontname='Arial')

        # Categorize packages by refactoring needs
        high_coupling = []
        unstable = []
        far_from_sequence = []
        circular_involved = []

        for package_name, metrics in self.analyzer.packages.items():
            if package_name == self.analyzer.package_name:
                continue

            if metrics.efferent_coupling > 5 or metrics.afferent_coupling > 5:
                high_coupling.append(package_name)
            
            if metrics.instability > 0.7:
                unstable.append(package_name)
            
            if metrics.distance_from_main_sequence > 0.5:
                far_from_sequence.append(package_name)
            
            if metrics.circular_deps:
                circular_involved.append(package_name)

        # Create clusters for different issues
        with dot.subgraph(name='cluster_high_coupling') as c:
            c.attr(label='High Coupling (Consider Splitting)', style='filled', 
                   fillcolor='#FFE6E6', fontweight='bold')
            for pkg in high_coupling:
                c.node(pkg, fillcolor='#FF6B6B')

        with dot.subgraph(name='cluster_unstable') as c:
            c.attr(label='Unstable (Consider Stabilizing)', style='filled',
                   fillcolor='#FFF3CD', fontweight='bold')
            for pkg in unstable:
                c.node(pkg, fillcolor='#FFD93D')

        with dot.subgraph(name='cluster_circular') as c:
            c.attr(label='Circular Dependencies (Break Cycles)', style='filled',
                   fillcolor='#F8D7DA', fontweight='bold')
            for pkg in circular_involved:
                c.node(pkg, fillcolor='#DC3545')

        self._render_graph(dot, output_path, format_type)

    def _create_package_label(self, package_name: str, metrics: PackageCouplingMetrics) -> str:
        """Create label for package node."""
        short_name = package_name.split('.')[-1]
        return (f"{short_name}\\n"
                f"Ce: {metrics.efferent_coupling}\\n"
                f"Ca: {metrics.afferent_coupling}\\n"
                f"I: {metrics.instability:.2f}\\n"
                f"Elements: {metrics.internal_elements}")

    def _get_coupling_color(self, metrics: PackageCouplingMetrics) -> str:
        """Get color based on coupling metrics."""
        if metrics.circular_deps:
            return '#FF6B6B'  # Red for circular dependencies
        elif metrics.instability > 0.8:
            return '#FFD93D'  # Yellow for high instability
        elif metrics.efferent_coupling > 5:
            return '#FFA500'  # Orange for high outgoing coupling
        elif metrics.afferent_coupling > 5:
            return '#87CEEB'  # Light blue for high incoming coupling
        else:
            return '#98FB98'  # Green for well-coupled

    def _get_distance_color(self, distance: float) -> str:
        """Get color based on distance from main sequence."""
        if distance > 0.7:
            return '#FF6B6B'  # Red - far from main sequence
        elif distance > 0.4:
            return '#FFD93D'  # Yellow - moderately far
        else:
            return '#98FB98'  # Green - close to main sequence

    def _render_graph(self, dot: graphviz.Digraph, output_path: Path, format_type: str) -> None:
        """Render graph to file."""
        try:
            if format_type == 'dot':
                with open(output_path, 'w', encoding='utf-8') as f:
                    f.write(dot.source)
                logging.info("Created DOT file: %s", output_path)
            else:
                dot.render(str(output_path.with_suffix('')), format=format_type, cleanup=True)
                logging.info("Created visualization: %s", output_path)
        except Exception as e:
            logging.error("Failed to render graph: %s", e)
            # Fallback: save DOT source
            dot_path = output_path.with_suffix('.dot')
            try:
                with open(dot_path, 'w', encoding='utf-8') as f:
                    f.write(dot.source)
                logging.info("Saved DOT source as fallback: %s", dot_path)
            except Exception as fallback_error:
                logging.error("Failed to save DOT fallback: %s", fallback_error)


def main() -> None:
    """Main entry point."""
    parser = argparse.ArgumentParser(description='Analyze package coupling and cohesion')
    parser.add_argument('--format', choices=['svg', 'png', 'pdf', 'dot'], default='svg',
                       help='Output format')
    parser.add_argument('--output-dir', type=Path, default=Path('docs'),
                       help='Output directory')
    parser.add_argument('--verbose', action='store_true',
                       help='Enable verbose logging')

    args = parser.parse_args()

    # Setup logging
    log_level = logging.DEBUG if args.verbose else logging.INFO
    logging.basicConfig(level=log_level, format='%(asctime)s - %(levelname)s - %(message)s')

    # Ensure output directory exists
    args.output_dir.mkdir(exist_ok=True)

    # Analyze coupling
    analyzer = CouplingAnalyzer('cadicalc', PROJECT_ROOT)
    analyzer.analyze()

    # Print metrics summary
    print("\n=== PACKAGE COUPLING ANALYSIS ===")
    print(f"{'Package':<25} {'Ce':<4} {'Ca':<4} {'I':<6} {'A':<6} {'D':<6} {'Issues'}")
    print("-" * 80)
    
    for package_name, metrics in analyzer.packages.items():
        if package_name == analyzer.package_name:
            continue
            
        issues = []
        if metrics.circular_deps:
            issues.append("Circular")
        if metrics.instability > 0.7:
            issues.append("Unstable")
        if metrics.distance_from_main_sequence > 0.5:
            issues.append("BadSequence")
        
        print(f"{package_name:<25} {metrics.efferent_coupling:<4} {metrics.afferent_coupling:<4} "
              f"{metrics.instability:<6.2f} {metrics.abstractness:<6.2f} "
              f"{metrics.distance_from_main_sequence:<6.2f} {', '.join(issues)}")

    if analyzer.circular_dependencies:
        print("\n=== CIRCULAR DEPENDENCIES FOUND ===")
        for i, cycle in enumerate(analyzer.circular_dependencies):
            print(f"Cycle {i+1}: {' -> '.join([*cycle, cycle[0]])}")

    # Generate visualizations
    visualizer = CouplingVisualizer(analyzer)
    
    visualizations = [
        ('coupling_overview', visualizer.create_coupling_overview),
        ('instability_chart', visualizer.create_instability_chart),
        ('circular_dependencies', visualizer.create_circular_dependencies_view),
        ('refactoring_recommendations', visualizer.create_refactoring_recommendations)
    ]

    for name, viz_func in visualizations:
        output_path = args.output_dir / f"{name}.{args.format}"
        logging.info("Creating %s...", name)
        viz_func(output_path, args.format)

    print(f"\nVisualizations saved to: {args.output_dir}")
    print("\nLegend:")
    print("Ce = Efferent Coupling (outgoing dependencies)")
    print("Ca = Afferent Coupling (incoming dependencies)")  
    print("I = Instability (Ce / (Ca + Ce))")
    print("A = Abstractness (public interface / total elements)")
    print("D = Distance from Main Sequence (|A + I - 1|)")


if __name__ == '__main__':
    main()
