# Type Stub File (.pyi) for rs_parser

## Overview

The `rs_parser.pyi` file provides complete type annotations for the Rust-based parser Python extension. This enables full IDE support and static type checking for users of the module.

## What is a .pyi file?

A `.pyi` file (Python Interface file or "stub file") contains type hints and function signatures without implementation. It tells IDEs and type checkers about the types used in a module, enabling:

- **Autocomplete**: IDEs can suggest methods, attributes, and parameters
- **Type Checking**: Tools like mypy can verify type correctness at development time
- **Documentation**: Inline help shows parameter types and return values
- **IntelliSense**: VS Code and PyCharm can provide rich editing experience

## Features of rs_parser.pyi

### Complete Type Coverage

All public classes and functions have full type annotations:

```python
def parse_rules_string(rule_string: str) -> List[Rule]: ...

class Number:
    number: float
    unit: Optional[Unit]
    
    def __init__(self, number: float, unit: Optional[Unit] = None) -> None: ...
    def __str__(self) -> str: ...
    def human_readable(self, translator: Optional[Callable[[str], str]] = None) -> str: ...
```

### Classes Included

- `Identifier` - Variable identifiers
- `Number` - Numeric values with optional units
- `Boolean` - Boolean values
- `Unit` - Measurement units (wrapper)
- `SiUnit` - SI units with prefixes
- `TimeUnit` - Time-based units
- `Expression` - Binary expressions
- `UnaryExpression` - Unary expressions
- `FunctionCall` - Function calls with arguments
- `Rule` - Complete rules

### Documentation

All classes and methods include docstrings:

```python
class Rule:
    """
    Represents a complete rule with identifier and expression.
    
    A rule has the format: identifier: expression
    For example: age_valid: age >= 35 and age <= 88
    
    Attributes:
        ident: The rule identifier (Identifier object)
        expr: The rule expression (Expression object)
    """
```

## Usage

### Installation

Place `rs_parser.pyi` next to the compiled module:

```powershell
# Windows
Copy-Item rs_parser.pyi target\release\rs_parser.pyi

# Linux/Mac
cp rs_parser.pyi target/release/rs_parser.pyi
```

The .pyi file must be in the same directory as `rs_parser.pyd` (or `.so` on Linux/Mac).

### In IDEs

Once installed, IDEs automatically detect the .pyi file:

**VS Code:**
- Hover over functions to see type signatures
- Get autocomplete for methods and attributes
- See parameter hints when calling functions
- Type errors highlighted in real-time (with Pylance)

**PyCharm:**
- Full IntelliSense with type information
- Quick documentation (Ctrl+Q / Cmd+J)
- Type checking warnings
- Refactoring support

### With Type Checkers

Run static type checking:

```bash
# mypy
mypy your_script.py

# pyright
pyright your_script.py
```

Example type-checked code:

```python
import rs_parser
from typing import List

def process_rules(rule_text: str) -> int:
    rules: List[rs_parser.Rule] = rs_parser.parse_rules_string(rule_text)
    
    for rule in rules:
        ident: rs_parser.Identifier = rule.ident
        expr: rs_parser.Expression = rule.expr
        print(f"Processing: {ident.ident}")
    
    return len(rules)
```

## Type Hints Provided

### Function Signatures

```python
parse_rules_string(rule_string: str) -> List[Rule]
```

### Optional Parameters

```python
def __init__(self, number: float, unit: Optional[Unit] = None) -> None
def human_readable(self, translator: Optional[Callable[[str], str]] = None) -> str
```

### Properties

```python
@property
def value(self) -> bool  # Boolean.value

@property
def number(self) -> float  # Boolean.number (1.0 or 0.0)
```

### Union Types

```python
unit: SiUnit | TimeUnit  # Can be either SiUnit or TimeUnit
a: Any  # Expression | Number | Boolean | Identifier | FunctionCall
```

## Benefits

### For Developers

1. **Faster Development**: Autocomplete reduces typing and lookup time
2. **Fewer Bugs**: Type checking catches errors before runtime
3. **Better Documentation**: See expected types without reading docs
4. **Refactoring Safety**: Type checker warns about breaking changes

### For Projects

1. **Maintainability**: Type hints serve as inline documentation
2. **Code Quality**: Static analysis catches type errors early
3. **IDE Support**: All developers get consistent IDE experience
4. **Python Best Practices**: Follows PEP 484 (Type Hints)

## Example IDE Experience

### Before (without .pyi)

```python
import rs_parser
rules = rs_parser.parse_rules_string("age: 35")
# IDE shows: rules: Unknown
# No autocomplete on rules[0]
# No type checking
```

### After (with .pyi)

```python
import rs_parser
rules = rs_parser.parse_rules_string("age: 35")
# IDE shows: rules: List[Rule]
# Autocomplete shows: rules[0].ident, rules[0].expr
# Type checking works: rule.ident.ident is str
```

## Compatibility

The .pyi file follows:
- **PEP 484**: Type Hints
- **PEP 561**: Distributing and Packaging Type Information
- **PEP 585**: Type Hinting Generics In Standard Collections

Compatible with:
- Python 3.8+
- mypy 0.900+
- pyright 1.1+
- Pylance (VS Code)
- PyCharm 2020+

## Testing

Verify the type stubs work:

```bash
python test_type_hints.py
```

This tests:
- All class constructors
- All methods and properties
- Return types
- Optional parameters
- Type annotations

## Maintenance

When adding new features to the Rust code:

1. Add the corresponding type annotations to `rs_parser.pyi`
2. Run `test_type_hints.py` to verify
3. Check with mypy: `mypy --strict test_type_hints.py`
4. Update documentation if needed

## Related Files

- `rs_parser.pyi` - This type stub file
- `src/python_compat.rs` - Rust implementation
- `test_type_hints.py` - Type stub validation
- `PYTHON_BINDINGS.md` - Complete API documentation

## References

- [PEP 484 - Type Hints](https://www.python.org/dev/peps/pep-0484/)
- [PEP 561 - Distributing Type Information](https://www.python.org/dev/peps/pep-0561/)
- [mypy Documentation](https://mypy.readthedocs.io/)
- [PyO3 Guide - Type Stubs](https://pyo3.rs/)
