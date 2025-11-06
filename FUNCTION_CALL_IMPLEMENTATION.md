# Function Call Support Implementation Summary

## Overview

We successfully implemented **function call support** in the parser to enable vector operations for complex score calculations like BCN Bio. This feature adds the ability to call functions with arguments in rule expressions.

## 1. Parser Extension (Points from previous session)

### Function Call Syntax
- **Format**: `function_name(arg1, arg2, ...)`
- **Empty parentheses required**: `func()` for zero arguments
- **Supports**:
  - Multiple arguments: `func(x, y, z)`
  - Expression arguments: `func(x + 1, y * 2)`
  - Nested calls: `outer(inner(x))`
  - Integration in expressions: `a + func(x) * b`

### Implementation Details
- **New Data Structure**: `FunctionCall` class in `parser_definitions.py`
- **Grammar Updates**: Modified `rules.py` to recognize function call syntax
- **Evaluation Support**: Functions preserve structure during evaluation
- **Test Coverage**: 27 comprehensive tests, all passing

## 2. Function Registry System (✅ Completed)

### Architecture

Created `cadicalc/parsers/function_registry.py` with:

1. **FunctionRegistry Class**
   - Manages function name → implementation mapping
   - Register/unregister custom functions
   - Execute function calls with context resolution
   - Singleton pattern via `get_registry()`

2. **Built-in Vector Functions**
   ```python
   # Vector arithmetic
   dot(vec1, vec2)           # Dot product
   multiply(vec1, vec2, ...) # Element-wise multiplication
   sum(values...)            # Sum of all elements
   mean(values...)           # Average of elements
   max(values...)            # Maximum value
   min(values...)            # Minimum value
   length(vector)            # Vector length (count)
   
   # Scalar functions
   abs(value)                # Absolute value
   round(value, decimals?)   # Round number
   ```

3. **Type System Integration**
   - Functions work with `Number` and `Boolean` types
   - Automatic conversion between types
   - Preserves unit information where appropriate

### Test Coverage

Created `tests/test_function_registry.py` with **42 tests**, all passing:
- 8 tests for registry operations (register, unregister, execute)
- 5 tests for dot product function
- 4 tests for element-wise multiplication
- 4 tests for sum function
- 3 tests for mean function
- 6 tests for max/min functions
- 3 tests for vector length
- 6 tests for scalar functions (abs, round)
- 3 integration tests (nested calls, identifier resolution)

## 3. Usage Examples

### Basic Vector Operations

```python
from cadicalc.parsers import get_registry, FunctionCall
from cadicalc.parsers.parser_definitions import Number

registry = get_registry()

# Dot product: [1, 2, 3] · [4, 5, 6] = 32
vec1 = [Number(1, None), Number(2, None), Number(3, None)]
vec2 = [Number(4, None), Number(5, None), Number(6, None)]

call = FunctionCall(name="dot", args=[vec1, vec2])
result = registry.execute(call)
# result.number == 32.0

# Sum: 1 + 2 + 3 + 4 = 10
call = FunctionCall(
    name="sum",
    args=[Number(1, None), Number(2, None), Number(3, None), Number(4, None)]
)
result = registry.execute(call)
# result.number == 10.0
```

### Custom Function Registration

```python
from cadicalc.parsers import get_registry
from cadicalc.parsers.parser_definitions import Number

registry = get_registry()

# Register custom function
def weighted_sum(*args: Number) -> Number:
    """Calculate weighted sum: sum(value * weight) for pairs of args."""
    if len(args) % 2 != 0:
        raise ValueError("weighted_sum requires even number of arguments")
    
    total = 0.0
    for i in range(0, len(args), 2):
        value = args[i].number
        weight = args[i + 1].number
        total += value * weight
    
    return Number(number=total, unit=None)

registry.register("weighted_sum", weighted_sum)

# Now use it: weighted_sum(10, 0.5, 20, 0.3) = 10*0.5 + 20*0.3 = 11
```

## 4. Next Steps: BCN Bio Score Integration

### A. Define BCN Bio Rules with Functions

Create a rule file like `bcn_bio.rules`:

```
# BCN Bio Score - Barcelona Clinic Liver Cancer biological subtype
# Uses vector operations for coefficient-based calculation

# Input parameters (will be provided by user)
# tumor_burden, afp_level, child_pugh_score, etc.

# Coefficient vectors (predefined in the model)
coefficients: [0.25, 0.35, 0.20, 0.15, 0.05]

# Measurement vector (constructed from inputs)
measurements: [tumor_burden, afp_level, child_pugh_score, bilirubin, albumin]

# Calculate BCN Bio score using dot product
bcn_bio_score: dot(measurements, coefficients)

# Risk categories
low_risk: bcn_bio_score < 0.3
moderate_risk: bcn_bio_score >= 0.3 and bcn_bio_score < 0.7
high_risk: bcn_bio_score >= 0.7
```

### B. Integrate with Score Evaluation

The existing `Score.evaluate()` method will automatically:
1. Parse the rules containing function calls
2. Resolve identifiers from the provided context
3. Execute function calls through the registry
4. Return final calculated values

```python
from cadicalc.score import score_from_text

# Load score definition
with open("bcn_bio.rules") as f:
    score = score_from_text(f.read(), description="BCN Bio Score")

# Evaluate with patient data
result = score.evaluate({
    "tumor_burden": 2.5,
    "afp_level": 150.0,
    "child_pugh_score": 7.0,
    "bilirubin": 1.2,
    "albumin": 3.5
})

# Get BCN Bio score
bcn_bio = result["bcn_bio_score"]
risk_level = "low" if result["low_risk"] else "moderate" if result["moderate_risk"] else "high"
```

### C. Extend with Additional Functions (If Needed)

```python
from cadicalc.parsers import get_registry
from cadicalc.parsers.parser_definitions import Number

registry = get_registry()

# Add BCN Bio specific functions
def normalize_range(value: Number, min_val: Number, max_val: Number) -> Number:
    """Normalize value to 0-1 range."""
    v = value.number
    min_v = min_val.number
    max_v = max_val.number
    normalized = (v - min_v) / (max_v - min_v)
    return Number(number=max(0.0, min(1.0, normalized)), unit=None)

registry.register("normalize", normalize_range)

# Use in rules:
# normalized_afp: normalize(afp_level, 0, 400)
```

## 5. Architecture Benefits

### Clean Separation of Concerns
- **Parser**: Handles syntax and structure
- **Registry**: Maps function names to implementations
- **Score**: Orchestrates evaluation with context

### Extensibility
- Easy to add new functions without modifying parser
- Custom functions can be registered per-application
- Type system ensures consistency

### Type Safety
- All functions work with `Number` and `Boolean` types
- Automatic type conversion where appropriate
- Clear error messages for type mismatches

### Testing
- Parser tests: 27 tests for function call syntax
- Registry tests: 42 tests for function implementations
- Integration tests: Verify end-to-end functionality

## 6. Files Modified/Created

### Created Files
1. `cadicalc/parsers/function_registry.py` (522 lines)
   - FunctionRegistry class
   - 9 built-in functions
   - Type conversion utilities

2. `tests/test_function_registry.py` (450 lines)
   - Comprehensive test coverage
   - 42 tests across 8 test classes

### Modified Files
1. `cadicalc/parsers/parser_definitions.py`
   - Added `FunctionCall` dataclass
   - Updated type annotations
   - Enhanced `evaluate_expression()` to handle function calls
   - Updated helper functions

2. `cadicalc/parsers/rules.py`
   - Added function call grammar
   - Implemented parse actions
   - Updated expression atom definition

3. `cadicalc/parsers/__init__.py`
   - Exported `FunctionCall`, `FunctionRegistry`, `get_registry()`

4. `tests/test_function_call.py` (created in previous session)
   - 27 parser tests for function call syntax

## 7. Performance Considerations

### Efficient Execution
- Function lookups are O(1) dictionary operations
- Vector operations use native Python lists
- No unnecessary copying of data

### Memory Management
- Functions operate on parser types (`Number`, `Boolean`)
- Results are created efficiently
- No memory leaks in registry

## 8. Documentation

### Docstrings
- All functions have comprehensive docstrings
- Include parameter descriptions
- Provide usage examples
- Document error conditions

### Type Hints
- Full type annotations throughout
- Clear function signatures
- Proper return types

## Summary

✅ **Completed Points 1 & 2:**
1. ✅ Defined vector arithmetic functions (dot, multiply, sum, mean, max, min, length, abs, round)
2. ✅ Created function registry mapping names to implementations

**Ready for Point 3:**
3. Update BCN Bio rules to use function calls

The foundation is now in place for implementing complex score calculations using vector operations. The BCN Bio score can be implemented as simple rule files that leverage the function registry for all mathematical operations.

---

**Test Results:**
- Parser function call tests: ✅ 27/27 passing
- Function registry tests: ✅ 42/42 passing
- Total: ✅ 69/69 tests passing

**Lines of Code:**
- Implementation: ~522 lines (function_registry.py)
- Tests: ~450 lines (test_function_registry.py)
- Documentation: Comprehensive docstrings throughout
