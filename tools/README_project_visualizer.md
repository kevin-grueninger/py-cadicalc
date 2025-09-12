# Project Visualizer Tool

## Overview

This script creates comprehensive visualizations of Python project structure at varying levels of detail, from coarse module overviews to detailed class diagrams.

## Features

- **4 Detail Levels**:
  - Level 1: Coarse module overview (top-level modules only)
  - Level 2: Detailed module structure (all submodules)
  - Level 3: Class and interface level (classes, inheritance, methods)
  - Level 4: Full detail (all elements, detailed relationships)

- **Multiple Output Formats**: SVG, PNG, PDF, DOT
- **Automatic Analysis**: Discovers modules, analyzes imports, extracts class relationships
- **Architectural Overview**: Shows high-level system architecture
- **Complexity Indicators**: Color-codes modules by complexity

## Dependencies

### Already Available in Project
The following dependencies are already available in the project's `pyproject.toml`:

- `graphviz = "0.20.3"` (dev dependency) - For generating graph visualizations

### Additional Dependencies Needed
You need to add the following dependency to your `pyproject.toml`:

```toml
[tool.poetry.group.dev.dependencies]
# ... existing dependencies ...
networkx = "^3.2.1"  # For graph analysis and manipulation
```

### System Dependencies
You also need to install Graphviz system package:

**Windows:**
```bash
# Using chocolatey
choco install graphviz

# Or download from: https://graphviz.org/download/
```

**Linux (Ubuntu/Debian):**
```bash
sudo apt-get install graphviz
```

**macOS:**
```bash
brew install graphviz
```

## Installation

1. Add networkx to your project dependencies:
```bash
poetry add --group dev networkx
```

2. Install system Graphviz (see above)

3. The tool is ready to use!

## Usage

### Basic Usage

Generate default visualization (level 2, SVG format):
```bash
cd tools/
python project_visualizer.py
```

### Advanced Usage

```bash
# Generate specific detail level
python project_visualizer.py --level 1  # Coarse overview
python project_visualizer.py --level 2  # Detailed modules  
python project_visualizer.py --level 3  # Class diagrams
python project_visualizer.py --level 4  # Full detail

# Different output formats
python project_visualizer.py --format png
python project_visualizer.py --format pdf
python project_visualizer.py --format dot

# Custom output directory
python project_visualizer.py --output-dir ../reports/

# Generate all levels at once
python project_visualizer.py --all

# Verbose logging
python project_visualizer.py --verbose
```

## Output Files

The script generates the following files in the `docs/` directory (or specified output directory):

### Level 1 - Coarse Overview
- `module_overview_coarse.svg` - Top-level modules with complexity indicators

### Level 2 - Detailed Modules  
- `module_structure_detailed.svg` - All modules grouped by package with dependency relationships

### Level 3 - Class Diagrams
- `class_interfaces_detailed.svg` - Classes with methods and inheritance relationships

### Level 4 - Full Detail
- `full_project_overview.svg` - Architecture summary
- `full_project_overview_modules.svg` - Detailed module structure
- `full_project_overview_classes.svg` - Detailed class diagrams

## Configuration

The tool automatically:
- Discovers all Python modules in the `cadicalc` package
- Analyzes import statements and dependencies  
- Extracts class definitions and relationships
- Groups components by architectural layers
- Color-codes elements by complexity and type

## Architectural Layers

The tool recognizes these architectural layers:
- **GUI**: User interface components (`cadicalc.gui.*`)
- **Logic**: Business logic and scoring (`cadicalc.logic.*`, `cadicalc.score.*`)
- **Data**: Data models and file handling (`cadicalc.patient.*`, `cadicalc.file.*`)
- **Utils**: Utilities and supporting code (`cadicalc.util.*`, `cadicalc.validators.*`, etc.)

## Troubleshooting

### Common Issues

1. **Import Error**: Make sure you're running from the tools/ directory or project root
2. **GraphViz Error**: Install system GraphViz package (see installation section)  
3. **NetworkX Error**: Add networkx dependency with `poetry add --group dev networkx`

### Performance Considerations

- Large projects may take time to analyze
- Level 4 (full detail) generates multiple large diagrams
- Use appropriate detail level for your needs

## Example Output

The visualizations will show:
- Module dependencies as arrows
- Class inheritance hierarchies  
- Complexity through color coding (green=simple, yellow=medium, red=complex)
- Architectural layer relationships
- Statistics and metrics

## Integration

You can integrate this tool into your development workflow:
- Run during code reviews to understand changes
- Generate documentation automatically  
- Monitor architectural evolution over time
- Identify overly complex modules that need refactoring
