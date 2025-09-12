#!/usr/bin/env python3
"""Debug script for project_visualizer."""

import sys
from pathlib import Path

# Add project root to path for imports
PROJECT_ROOT = Path(__file__).parent.parent
print(f"PROJECT_ROOT: {PROJECT_ROOT}")
sys.path.insert(0, str(PROJECT_ROOT))
print(f"sys.path[0]: {sys.path[0]}")

import importlib.util
cadicalc_spec = importlib.util.find_spec("cadicalc")
if cadicalc_spec:
    print(f"Found cadicalc at: {cadicalc_spec.origin}")
else:
    print("cadicalc not found")

# Test analyzer
try:
    import argparse
    import ast
    import logging
    from collections import defaultdict
    from dataclasses import dataclass, field
    from enum import Enum
    from typing import Dict, List, Optional, Set
    
    import graphviz
    import networkx as nx
    
    print("All imports successful!")
    
    # Test basic functionality
    class DetailLevel(Enum):
        COARSE = 1
        DETAILED = 2
        CLASSES = 3
        FULL = 4
    
    @dataclass
    class ModuleInfo:
        name: str
        path: Optional[Path] = None
        imports: Set[str] = field(default_factory=set)
        classes: List[str] = field(default_factory=list)
        functions: List[str] = field(default_factory=list)
        is_package: bool = False
        
    print("Classes defined successfully!")
    
    # Test analyzer initialization
    package_name = 'cadicalc'
    package_root = PROJECT_ROOT / package_name
    print(f"Package root: {package_root}")
    print(f"Package exists: {package_root.exists()}")
    
    if package_root.exists():
        py_files = list(package_root.rglob("*.py"))
        print(f"Found {len(py_files)} Python files")
        for i, f in enumerate(py_files[:5]):  # Show first 5
            print(f"  {i+1}: {f}")
        if len(py_files) > 5:
            print(f"  ... and {len(py_files)-5} more")
    
except Exception as e:
    print(f"Error: {e}")
    import traceback
    traceback.print_exc()
