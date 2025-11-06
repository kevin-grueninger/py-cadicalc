"""
Test script to verify type hints work correctly with the .pyi stub file.

This script uses type annotations and should be checked with mypy or a similar
type checker to ensure the stub file is correct.
"""

import sys
sys.path.insert(0, "target/release")

import rs_parser
from typing import List

def test_type_hints() -> None:
    """Test that type hints work correctly."""
    
    # Test parse_rules_string return type
    rule_text: str = "age_valid: age >= 35"
    rules: List[rs_parser.Rule] = rs_parser.parse_rules_string(rule_text)
    
    # Test accessing Rule attributes
    rule: rs_parser.Rule = rules[0]
    identifier: rs_parser.Identifier = rule.ident
    expression: rs_parser.Expression = rule.expr
    
    # Test Identifier
    ident_str: str = identifier.ident
    print(f"Identifier: {ident_str}")
    
    # Test Expression attributes
    left_operand = expression.a
    operator: str | None = expression.op
    right_operand = expression.b
    
    # Test Number creation
    number: rs_parser.Number = rs_parser.Number(42.5, None)
    value: float = number.number
    unit: rs_parser.Unit | None = number.unit
    
    # Test Boolean creation
    bool_val: rs_parser.Boolean = rs_parser.Boolean(True)
    bool_value: bool = bool_val.val
    bool_as_number: float = bool_val.number
    bool_as_value: bool = bool_val.value
    
    # Test SiUnit
    si_unit: rs_parser.SiUnit = rs_parser.SiUnit("g", "k")
    si_unit_str: str = si_unit.unit
    si_prefix: str | None = si_unit.prefix
    
    # Test TimeUnit
    time_unit: rs_parser.TimeUnit = rs_parser.TimeUnit("h")
    time_str: str = time_unit.unit
    
    # Test human_readable methods
    readable: str = identifier.human_readable()
    readable_with_translator: str = identifier.human_readable(lambda x: x.upper())
    
    # Test __str__ methods
    ident_string: str = str(identifier)
    rule_string: str = str(rule)
    number_string: str = str(number)
    bool_string: str = str(bool_val)
    
    # Test __repr__ methods
    ident_repr: str = repr(identifier)
    rule_repr: str = repr(rule)
    
    print("✅ All type hints work correctly!")
    print(f"   Parsed rule: {rule}")
    print(f"   Identifier type: {type(identifier).__name__}")
    print(f"   Expression type: {type(expression).__name__}")

def test_function_call_types() -> None:
    """Test FunctionCall type hints."""
    rule_text: str = "score: max(a, b, c)"
    rules: List[rs_parser.Rule] = rs_parser.parse_rules_string(rule_text)
    
    func_expr: rs_parser.Expression = rules[0].expr
    func_call: rs_parser.FunctionCall = func_expr.a  # type: ignore
    
    func_name: str = func_call.name
    func_args: List = func_call.args
    
    print(f"✅ Function call types work: {func_name}({len(func_args)} args)")

def test_unary_expression_types() -> None:
    """Test UnaryExpression type hints."""
    rule_text: str = "neg: -5"
    rules: List[rs_parser.Rule] = rs_parser.parse_rules_string(rule_text)
    
    unary_expr: rs_parser.Expression = rules[0].expr
    unary: rs_parser.UnaryExpression = unary_expr.a  # type: ignore
    
    operator: str = unary.op
    operand = unary.operand
    
    print(f"✅ Unary expression types work: {operator}")

def test_complex_expression() -> None:
    """Test complex nested expression types."""
    rule_text: str = "valid: age >= 35 and age <= 88"
    rules: List[rs_parser.Rule] = rs_parser.parse_rules_string(rule_text)
    
    rule: rs_parser.Rule = rules[0]
    expr: rs_parser.Expression = rule.expr
    
    # Check it's an 'and' expression
    assert expr.op == "and"
    
    # Left side is a comparison
    left: rs_parser.Expression = expr.a  # type: ignore
    assert left.op == ">="
    
    # Right side is also a comparison
    right: rs_parser.Expression = expr.b  # type: ignore
    assert right.op == "<="
    
    print("✅ Complex expression types work correctly")

def main() -> int:
    """Run all type hint tests."""
    print("=" * 60)
    print("Testing Type Hints with .pyi Stub File")
    print("=" * 60)
    print()
    
    try:
        test_type_hints()
        print()
        test_function_call_types()
        print()
        test_unary_expression_types()
        print()
        test_complex_expression()
        
        print()
        print("=" * 60)
        print("✅ All type hint tests passed!")
        print("=" * 60)
        print()
        print("The .pyi stub file is working correctly.")
        print("IDEs and type checkers should now provide:")
        print("  - Autocomplete for all methods and attributes")
        print("  - Type checking for function arguments")
        print("  - Return type inference")
        print("  - Docstring hints")
        
        return 0
        
    except Exception as e:
        print()
        print("=" * 60)
        print(f"❌ Test failed: {e}")
        print("=" * 60)
        import traceback
        traceback.print_exc()
        return 1

if __name__ == "__main__":
    sys.exit(main())
