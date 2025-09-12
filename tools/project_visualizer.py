#!/usr/bin/env python3
"""Project Visualizer Tool.

Creates comprehensive visualizations of Python project structure at varying detail levels.

Usage:
    python project_visualizer.py [--level LEVEL] [--format FORMAT] [--output-dir DIR]

Levels:
    1: Coarse module overview (top-level modules only)
    2: Detailed module structure (all submodules)  
    3: Class and interface level (classes, inheritance, methods)
    4: Full detail (all elements, detailed relationships)

Formats: svg, png, pdf, dot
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
from typing import Dict, List, Optional, Set

import graphviz
import networkx as nx

# Add project root to path for imports
PROJECT_ROOT = Path(__file__).parent.parent
sys.path.insert(0, str(PROJECT_ROOT))

try:
    # Test if we can import the package - this validates the path setup
    import importlib.util
    cadicalc_spec = importlib.util.find_spec("cadicalc")
    if cadicalc_spec is None:
        raise ImportError("cadicalc package not found")
    logging.debug("cadicalc package found successfully")
except ImportError as e:
    logging.error("Error finding cadicalc package: %s", e)
    logging.error("Please ensure you're running this from the project root or tools directory")
    sys.exit(1)


class DetailLevel(Enum):
    """Visualization detail levels."""
    COARSE = 1
    DETAILED = 2
    CLASSES = 3
    FULL = 4


@dataclass
class ModuleInfo:
    """Information about a Python module."""
    name: str
    path: Optional[Path] = None
    imports: Set[str] = field(default_factory=set)
    classes: List[str] = field(default_factory=list)
    functions: List[str] = field(default_factory=list)
    is_package: bool = False
    parent: Optional[str] = None
    submodules: Set[str] = field(default_factory=set)


@dataclass
class ClassInfo:
    """Information about a Python class."""
    name: str
    module: str
    bases: List[str] = field(default_factory=list)
    methods: List[str] = field(default_factory=list)
    attributes: List[str] = field(default_factory=list)
    docstring: Optional[str] = None


class ProjectAnalyzer:
    """Analyzes Python project structure for visualization."""

    def __init__(self, package_name: str, project_root: Path):
        self.package_name = package_name
        self.project_root = project_root
        self.package_root = project_root / package_name
        self.modules: Dict[str, ModuleInfo] = {}
        self.classes: Dict[str, ClassInfo] = {}
        self.import_graph = nx.DiGraph()

    def analyze(self) -> None:
        """Perform complete project analysis."""
        logging.info("Starting project analysis...")
        self._discover_modules()
        self._analyze_imports()
        self._analyze_classes()
        self._build_import_graph()
        logging.info("Analysis complete: %d modules, %d classes",
                    len(self.modules), len(self.classes))

    def _discover_modules(self) -> None:
        """Discover all Python modules in the package."""
        logging.info("Discovering modules...")

        for py_file in self.package_root.rglob("*.py"):
            if self._should_skip_file(py_file):
                continue

            module_name = self._file_to_module_name(py_file)
            if not module_name or not module_name.startswith(self.package_name):
                continue

            parent = self._get_parent_module(module_name)

            self.modules[module_name] = ModuleInfo(
                name=module_name,
                path=py_file,
                is_package=py_file.name == "__init__.py",
                parent=parent
            )

            if parent and parent in self.modules:
                self.modules[parent].submodules.add(module_name)

    def _should_skip_file(self, py_file: Path) -> bool:
        """Check if file should be skipped during analysis."""
        return py_file.name.startswith("_") and py_file.name != "__init__.py"

    def _file_to_module_name(self, py_file: Path) -> Optional[str]:
        """Convert file path to module name."""
        rel_path = py_file.relative_to(self.project_root)
        module_parts = list(rel_path.parts[:-1])

        if py_file.name == "__init__.py":
            return ".".join(module_parts) if module_parts else self.package_name
        else:
            module_parts.append(py_file.stem)
            return ".".join(module_parts)

    def _get_parent_module(self, module_name: str) -> Optional[str]:
        """Get parent module name."""
        if "." not in module_name:
            return None
        return ".".join(module_name.split(".")[:-1])

    def _analyze_imports(self) -> None:
        """Analyze import statements in each module."""
        logging.info("Analyzing imports...")

        for module_name, module_info in self.modules.items():
            if not module_info.path or not module_info.path.exists():
                continue

            try:
                tree = self._parse_file(module_info.path)
                if tree:
                    self._extract_imports_from_ast(tree, module_info, module_name)
            except Exception as e:
                logging.warning("Failed to analyze imports for %s: %s", module_name, e)

    def _parse_file(self, file_path: Path) -> Optional[ast.AST]:
        """Parse Python file to AST."""
        try:
            with open(file_path, 'r', encoding='utf-8') as f:
                return ast.parse(f.read())
        except Exception:
            return None

    def _extract_imports_from_ast(self, tree: ast.AST, module_info: ModuleInfo,
                                module_name: str) -> None:
        """Extract import information from AST."""
        for node in ast.walk(tree):
            if isinstance(node, ast.Import):
                self._handle_import(node, module_info)
            elif isinstance(node, ast.ImportFrom):
                self._handle_import_from(node, module_info, module_name)

    def _handle_import(self, node: ast.Import, module_info: ModuleInfo) -> None:
        """Handle regular import statements."""
        for alias in node.names:
            if alias.name.startswith(self.package_name):
                module_info.imports.add(alias.name)

    def _handle_import_from(self, node: ast.ImportFrom, module_info: ModuleInfo,
                          module_name: str) -> None:
        """Handle from-import statements."""
        if node.module and node.module.startswith(self.package_name):
            module_info.imports.add(node.module)
        elif node.module and node.level > 0:
            # Handle relative imports
            resolved = self._resolve_relative_import(node, module_name)
            if resolved and resolved.startswith(self.package_name):
                module_info.imports.add(resolved)

    def _resolve_relative_import(self, node: ast.ImportFrom, module_name: str) -> Optional[str]:
        """Resolve relative import to absolute module name."""
        base_parts = module_name.split(".")[:-1] if "." in module_name else []
        if node.module:
            return ".".join([*base_parts, node.module])
        else:
            return ".".join(base_parts) if base_parts else None

    def _analyze_classes(self) -> None:
        """Analyze class definitions and relationships."""
        logging.info("Analyzing classes...")

        for module_name, module_info in self.modules.items():
            if not module_info.path or not module_info.path.exists():
                continue

            try:
                tree = self._parse_file(module_info.path)
                if tree:
                    self._extract_classes_from_ast(tree, module_info, module_name)
            except Exception as e:
                logging.warning("Failed to analyze classes for %s: %s", module_name, e)

    def _extract_classes_from_ast(self, tree: ast.AST, module_info: ModuleInfo,
                                module_name: str) -> None:
        """Extract class information from AST."""
        for node in ast.walk(tree):
            if isinstance(node, ast.ClassDef):
                self._process_class_def(node, module_info, module_name)
            elif isinstance(node, ast.FunctionDef):
                module_info.functions.append(node.name)

    def _process_class_def(self, node: ast.ClassDef, module_info: ModuleInfo,
                          module_name: str) -> None:
        """Process a class definition node."""
        class_name = f"{module_name}.{node.name}"

        bases = self._extract_base_classes(node)
        methods, attributes = self._extract_class_members(node)
        docstring = ast.get_docstring(node)

        self.classes[class_name] = ClassInfo(
            name=node.name,
            module=module_name,
            bases=bases,
            methods=methods,
            attributes=attributes,
            docstring=docstring
        )

        module_info.classes.append(node.name)

    def _extract_base_classes(self, node: ast.ClassDef) -> List[str]:
        """Extract base class names from class definition."""
        bases = []
        for base in node.bases:
            if isinstance(base, ast.Name):
                bases.append(base.id)
            elif isinstance(base, ast.Attribute):
                base_name = self._get_attribute_name(base)
                if base_name:
                    bases.append(base_name)
        return bases

    def _extract_class_members(self, node: ast.ClassDef) -> tuple[List[str], List[str]]:
        """Extract methods and attributes from class definition."""
        methods = []
        attributes = []

        for item in node.body:
            if isinstance(item, ast.FunctionDef):
                methods.append(item.name)
            elif isinstance(item, ast.AnnAssign) and isinstance(item.target, ast.Name):
                attributes.append(item.target.id)

        return methods, attributes

    def _get_attribute_name(self, node: ast.Attribute) -> Optional[str]:
        """Extract full attribute name from AST node."""
        if isinstance(node.value, ast.Name):
            return f"{node.value.id}.{node.attr}"
        elif isinstance(node.value, ast.Attribute):
            parent = self._get_attribute_name(node.value)
            return f"{parent}.{node.attr}" if parent else None
        return None

    def _build_import_graph(self) -> None:
        """Build networkx graph of import relationships."""
        for module_name, module_info in self.modules.items():
            node_attrs = {
                'type': 'package' if module_info.is_package else 'module',
                'classes': len(module_info.classes),
                'functions': len(module_info.functions)
            }
            self.import_graph.add_node(module_name, **node_attrs)

            for imported_module in module_info.imports:
                if imported_module in self.modules:
                    self.import_graph.add_edge(module_name, imported_module)


class ProjectVisualizer:
    """Creates graphical visualizations of project structure."""

    def __init__(self, analyzer: ProjectAnalyzer):
        self.analyzer = analyzer
        self.colors = {
            'package': '#E8F4F8',
            'module': '#B8E6B8',
            'class': '#FFE6CC',
            'function': '#F0E68C'
        }

    def create_visualization(self, level: DetailLevel, output_path: Path,
                           format_type: str = 'svg') -> None:
        """Create visualization at specified detail level."""
        logging.info("Creating %s level visualization...", level.name)

        visualizers = {
            DetailLevel.COARSE: self._create_coarse_overview,
            DetailLevel.DETAILED: self._create_detailed_modules,
            DetailLevel.CLASSES: self._create_class_diagram,
            DetailLevel.FULL: self._create_full_diagram
        }

        visualizer = visualizers.get(level)
        if visualizer:
            visualizer(output_path, format_type)

    def _create_coarse_overview(self, output_path: Path, format_type: str) -> None:
        """Create coarse module overview showing only top-level modules."""
        dot = graphviz.Digraph(comment='Project Module Overview - Coarse')
        self._setup_graph_style(dot)

        top_level_modules = self._get_top_level_modules()

        for module_name in sorted(top_level_modules):
            self._add_top_level_module_node(dot, module_name)

        self._add_top_level_dependencies(dot, top_level_modules)
        self._render_graph(dot, output_path, format_type)

    def _setup_graph_style(self, dot: graphviz.Digraph) -> None:
        """Setup common graph styling."""
        dot.attr(rankdir='TB', bgcolor='white', fontname='Arial')
        dot.attr('node', shape='box', style='rounded,filled', fontname='Arial')
        dot.attr('edge', fontname='Arial')

    def _get_top_level_modules(self) -> Set[str]:
        """Get top-level modules (direct children of main package)."""
        top_level = set()
        for module_name in self.analyzer.modules:
            parts = module_name.split('.')
            if len(parts) == 2 and parts[0] == self.analyzer.package_name:
                top_level.add(module_name)
        return top_level

    def _add_top_level_module_node(self, dot: graphviz.Digraph, module_name: str) -> None:
        """Add node for top-level module."""
        module_info = self.analyzer.modules[module_name]
        label = module_name.split('.')[-1]

        class_count = self._count_module_classes(module_info)
        fillcolor = self._get_complexity_color(class_count)

        dot.node(
            module_name,
            label=f"{label}\\n({class_count} classes)",
            fillcolor=fillcolor
        )

    def _count_module_classes(self, module_info: ModuleInfo) -> int:
        """Count classes in module including submodules."""
        count = len(module_info.classes)
        for sub in module_info.submodules:
            if sub in self.analyzer.modules:
                count += len(self.analyzer.modules[sub].classes)
        return count

    def _get_complexity_color(self, class_count: int) -> str:
        """Get color based on complexity."""
        if class_count > 10:
            return '#FF6B6B'  # High complexity
        elif class_count > 5:
            return '#FFD93D'  # Medium complexity
        else:
            return '#6BCF7F'  # Low complexity

    def _add_top_level_dependencies(self, dot: graphviz.Digraph,
                                  top_level_modules: Set[str]) -> None:
        """Add dependency edges between top-level modules."""
        for module_name in top_level_modules:
            module_info = self.analyzer.modules[module_name]
            for imported in module_info.imports:
                imported_top = self._get_top_level_module(imported)
                if imported_top in top_level_modules and imported_top != module_name:
                    dot.edge(module_name, imported_top)

    def _get_top_level_module(self, module_name: str) -> str:
        """Get the top-level module name from a full module path."""
        parts = module_name.split('.')
        if len(parts) >= 2 and parts[0] == self.analyzer.package_name:
            return '.'.join(parts[:2])
        return module_name

    def _create_detailed_modules(self, output_path: Path, format_type: str) -> None:
        """Create detailed module structure showing all modules and submodules."""
        dot = graphviz.Digraph(comment='Project Module Structure - Detailed')
        self._setup_graph_style(dot)
        dot.attr(size='20,30')
        dot.attr('node', fontsize='10')
        dot.attr('edge', fontsize='8')

        self._add_module_subgraphs(dot)
        self._add_module_dependencies(dot)
        self._render_graph(dot, output_path, format_type)

    def _add_module_subgraphs(self, dot: graphviz.Digraph) -> None:
        """Add subgraphs for each top-level module."""
        module_groups = self._group_modules_by_top_level()

        for group_name, modules in module_groups.items():
            if group_name == self.analyzer.package_name:
                continue

            self._create_module_subgraph(dot, group_name, modules)

    def _group_modules_by_top_level(self) -> Dict[str, List[str]]:
        """Group modules by top-level package."""
        module_groups = defaultdict(list)
        for module_name in self.analyzer.modules:
            parts = module_name.split('.')
            if len(parts) >= 2:
                top_level = '.'.join(parts[:2])
                module_groups[top_level].append(module_name)
        return module_groups

    def _create_module_subgraph(self, dot: graphviz.Digraph, group_name: str,
                              modules: List[str]) -> None:
        """Create subgraph for a module group."""
        cluster_name = f'cluster_{group_name.replace(".", "_")}'
        
        # Create cluster manually since graphviz context manager has issues
        dot.attr('graph', cluster='true')
        for module_name in sorted(modules):
            self._add_detailed_module_node(dot, module_name)
            # Add cluster assignment by prefixing node names
            dot.node(module_name, cluster=cluster_name)

    def _add_detailed_module_node(self, subgraph, module_name: str) -> None:
        """Add detailed node for a module."""
        module_info = self.analyzer.modules[module_name]
        label = module_name.split('.')[-1]

        if module_info.classes or module_info.functions:
            label += f"\\n({len(module_info.classes)}c, {len(module_info.functions)}f)"

        fillcolor = (self.colors['package'] if module_info.is_package
                    else self.colors['module'])
        subgraph.node(module_name, label=label, fillcolor=fillcolor)

    def _add_module_dependencies(self, dot: graphviz.Digraph) -> None:
        """Add dependency edges between modules."""
        for module_name, module_info in self.analyzer.modules.items():
            for imported in module_info.imports:
                if imported in self.analyzer.modules:
                    dot.edge(module_name, imported, color='#666666')

    def _create_class_diagram(self, output_path: Path, format_type: str) -> None:
        """Create class-level diagram showing classes and their relationships."""
        dot = graphviz.Digraph(comment='Project Class Diagram')
        self._setup_graph_style(dot)
        dot.attr(size='30,40')
        dot.attr('node', shape='record', fontsize='10')
        dot.attr('edge', fontsize='8')

        self._add_class_subgraphs(dot)
        self._add_inheritance_relationships(dot)
        self._render_graph(dot, output_path, format_type)

    def _add_class_subgraphs(self, dot: graphviz.Digraph) -> None:
        """Add subgraphs for classes grouped by module."""
        class_groups = self._group_classes_by_module()

        for _module_name, classes in class_groups.items():
            if len(classes) < 2:
                continue
            self._create_class_subgraph(dot, classes)

    def _group_classes_by_module(self) -> Dict[str, List[tuple]]:
        """Group classes by their module."""
        class_groups = defaultdict(list)
        for class_name, class_info in self.analyzer.classes.items():
            class_groups[class_info.module].append((class_name, class_info))
        return class_groups

    def _create_class_subgraph(self, dot: graphviz.Digraph,
                             classes: List[tuple]) -> None:
        """Create subgraph for classes in a module."""
        # Simplified approach without context manager
        for class_name, class_info in classes:
            self._add_class_node(dot, class_name, class_info)

    def _add_class_node(self, subgraph, class_name: str, class_info: ClassInfo) -> None:
        """Add node for a class."""
        methods_str = "\\l".join(class_info.methods[:5])
        if len(class_info.methods) > 5:
            methods_str += "\\l..."

        label = f"{class_info.name}|{methods_str}\\l"
        subgraph.node(class_name, label=label, fillcolor=self.colors['class'])

    def _add_inheritance_relationships(self, dot: graphviz.Digraph) -> None:
        """Add inheritance relationships between classes."""
        for class_name, class_info in self.analyzer.classes.items():
            for base in class_info.bases:
                base_full_name = self._resolve_class_name(base, class_info.module)
                if base_full_name and base_full_name in self.analyzer.classes:
                    dot.edge(
                        base_full_name,
                        class_name,
                        arrowhead='empty',
                        color='#0066CC',
                        style='solid'
                    )

    def _resolve_class_name(self, class_name: str, current_module: str) -> Optional[str]:
        """Resolve a class name to its full module path."""
        full_name = f"{current_module}.{class_name}"
        if full_name in self.analyzer.classes:
            return full_name

        for full_class_name, class_info in self.analyzer.classes.items():
            if class_info.name == class_name:
                return full_class_name

        return None

    def _create_full_diagram(self, output_path: Path, format_type: str) -> None:
        """Create comprehensive diagram with all details."""
        # Create multiple diagrams for full overview
        self._create_detailed_modules(
            output_path.with_name(output_path.stem + '_modules' + output_path.suffix),
            format_type
        )
        self._create_class_diagram(
            output_path.with_name(output_path.stem + '_classes' + output_path.suffix),
            format_type
        )

        # Create summary overview
        self._create_summary_overview(output_path, format_type)

    def _create_summary_overview(self, output_path: Path, format_type: str) -> None:
        """Create summary overview diagram."""
        dot = graphviz.Digraph(comment='Project Full Overview')
        self._setup_graph_style(dot)
        dot.attr(rankdir='LR')

        self._add_statistics_node(dot)
        self._add_architecture_overview(dot)

        self._render_graph(dot, output_path, format_type)

    def _add_statistics_node(self, dot: graphviz.Digraph) -> None:
        """Add project statistics node."""
        stats_label = (
            f"Project Statistics\\n"
            f"Modules: {len(self.analyzer.modules)}\\n"
            f"Classes: {len(self.analyzer.classes)}\\n"
            f"Dependencies: {self.analyzer.import_graph.number_of_edges()}"
        )
        dot.node('stats', label=stats_label, fillcolor='#E6E6FA', shape='note')

    def _add_architecture_overview(self, dot: graphviz.Digraph) -> None:
        """Add high-level architecture overview."""
        layers = {
            'GUI': ['gui'],
            'Logic': ['logic', 'score'],
            'Data': ['patient', 'file'],
            'Utils': ['util', 'validators', 'translate', 'resource']
        }

        for layer_name, module_prefixes in layers.items():
            modules_in_layer = self._find_modules_for_layer(module_prefixes)
            if modules_in_layer:
                dot.node(
                    layer_name.lower(),
                    label=f"{layer_name}\\n({len(modules_in_layer)} modules)",
                    fillcolor=self._get_layer_color(layer_name),
                    shape='component'
                )

        # Add layer dependencies
        self._add_layer_dependencies(dot)

    def _find_modules_for_layer(self, module_prefixes: List[str]) -> List[str]:
        """Find modules that belong to an architectural layer."""
        return [
            name for name in self.analyzer.modules.keys()
            if any(f'.{prefix}' in name or name.endswith(f'.{prefix}')
                  for prefix in module_prefixes)
        ]

    def _get_layer_color(self, layer: str) -> str:
        """Get color for architectural layer."""
        colors = {
            'GUI': '#FFB6C1',
            'Logic': '#98FB98',
            'Data': '#87CEEB',
            'Utils': '#DDA0DD'
        }
        return colors.get(layer, '#F0F0F0')

    def _add_layer_dependencies(self, dot: graphviz.Digraph) -> None:
        """Add dependencies between architectural layers."""
        dot.edge('gui', 'logic', label='uses')
        dot.edge('logic', 'data', label='processes')
        dot.edge('gui', 'utils', label='utilizes')
        dot.edge('logic', 'utils', label='utilizes')
        dot.edge('data', 'utils', label='depends on')

    def _render_graph(self, dot: graphviz.Digraph, output_path: Path,
                     format_type: str) -> None:
        """Render graphviz graph to file."""
        try:
            if format_type == 'dot':
                # Just save the DOT source without rendering
                with open(output_path, 'w', encoding='utf-8') as f:
                    f.write(dot.source)
                logging.info("Created DOT file: %s", output_path)
            else:
                dot.render(
                    str(output_path.with_suffix('')),
                    format=format_type,
                    cleanup=True
                )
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
                raise


def main() -> None:
    """Main entry point."""
    parser = argparse.ArgumentParser(
        description='Create project structure visualizations'
    )
    parser.add_argument(
        '--level',
        type=int,
        choices=[1, 2, 3, 4],
        default=2,
        help='Detail level (1=coarse, 2=detailed, 3=classes, 4=full)'
    )
    parser.add_argument(
        '--format',
        choices=['svg', 'png', 'pdf', 'dot'],
        default='svg',
        help='Output format'
    )
    parser.add_argument(
        '--output-dir',
        type=Path,
        default=Path('docs'),
        help='Output directory'
    )
    parser.add_argument(
        '--all',
        action='store_true',
        help='Generate all detail levels'
    )
    parser.add_argument(
        '--verbose',
        action='store_true',
        help='Enable verbose logging'
    )

    args = parser.parse_args()

    # Setup logging first
    log_level = logging.DEBUG if args.verbose else logging.INFO
    logging.basicConfig(
        level=log_level,
        format='%(asctime)s - %(levelname)s - %(message)s'
    )

    logging.info("Project Visualizer starting...")
    logging.info("Arguments: %s", args)

    # Ensure output directory exists
    args.output_dir.mkdir(exist_ok=True)
    logging.info("Output directory: %s", args.output_dir.absolute())

    # Initialize analyzer
    analyzer = ProjectAnalyzer('cadicalc', PROJECT_ROOT)

    try:
        analyzer.analyze()
        visualizer = ProjectVisualizer(analyzer)

        if args.all:
            levels = [
                (DetailLevel.COARSE, 'module_overview_coarse'),
                (DetailLevel.DETAILED, 'module_structure_detailed'),
                (DetailLevel.CLASSES, 'class_interfaces_detailed'),
                (DetailLevel.FULL, 'full_project_overview')
            ]
        else:
            levels = [(
                DetailLevel(args.level),
                f'project_visualization_level_{args.level}'
            )]

        logging.info("Will generate %d visualization(s)", len(levels))

        for level, filename in levels:
            output_path = args.output_dir / f"{filename}.{args.format}"
            logging.info("Creating %s -> %s", level.name, output_path)
            visualizer.create_visualization(level, output_path, args.format)

        logging.info("Visualization generation complete!")

    except Exception as e:
        logging.error("Error during analysis/visualization: %s", e)
        import traceback
        logging.debug("Full traceback: %s", traceback.format_exc())
        raise


if __name__ == '__main__':
    main()
