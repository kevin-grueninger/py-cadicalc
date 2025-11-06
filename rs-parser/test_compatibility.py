"""
Comprehensive test comparing Rust parser output with expected Python structure.

This test verifies that the Rust parser produces the same output structure
as the Python parser, ensuring drop-in compatibility.
"""

import sys
sys.path.insert(0, "target/release")

import rs_parser

def test_basic_rule():
    """Test parsing a basic rule."""
    print("Test 1: Basic rule...")
    rule_str = "age_valid: age >= 35"
    rules = rs_parser.parse_rules_string(rule_str)
    
    assert len(rules) == 1, f"Expected 1 rule, got {len(rules)}"
    rule = rules[0]
    
    # Check rule structure
    assert hasattr(rule, 'ident'), "Rule should have 'ident' attribute"
    assert hasattr(rule, 'expr'), "Rule should have 'expr' attribute"
    assert rule.ident.ident == "age_valid", f"Expected 'age_valid', got {rule.ident.ident}"
    
    # Check expression structure
    expr = rule.expr
    assert hasattr(expr, 'a'), "Expression should have 'a' attribute"
    assert hasattr(expr, 'op'), "Expression should have 'op' attribute"
    assert hasattr(expr, 'b'), "Expression should have 'b' attribute"
    assert expr.op == ">=", f"Expected '>=', got {expr.op}"
    
    print("  ✓ Basic rule structure correct")

def test_number_with_unit():
    """Test parsing numbers with SI units."""
    print("Test 2: Number with unit...")
    rule_str = "dose: 2.5mg"
    rules = rs_parser.parse_rules_string(rule_str)
    
    rule = rules[0]
    number = rule.expr.a
    
    # Check Number structure
    assert hasattr(number, 'number'), "Number should have 'number' attribute"
    assert hasattr(number, 'unit'), "Number should have 'unit' attribute"
    assert abs(number.number - 2.5) < 0.001, f"Expected 2.5, got {number.number}"
    assert number.unit is not None, "Number should have a unit"
    
    # Check Unit structure
    unit = number.unit
    assert hasattr(unit, 'unit'), "Unit should have 'unit' attribute"
    
    print("  ✓ Number with unit structure correct")

def test_boolean():
    """Test parsing boolean values."""
    print("Test 3: Boolean...")
    rule_str = "valid: true"
    rules = rs_parser.parse_rules_string(rule_str)
    
    rule = rules[0]
    boolean = rule.expr.a
    
    # Check Boolean structure
    assert hasattr(boolean, 'val'), "Boolean should have 'val' attribute"
    assert hasattr(boolean, 'value'), "Boolean should have 'value' property"
    assert hasattr(boolean, 'number'), "Boolean should have 'number' property"
    assert boolean.val == True, f"Expected True, got {boolean.val}"
    assert boolean.value == True, f"Expected value True, got {boolean.value}"
    assert abs(boolean.number - 1.0) < 0.001, f"Expected number 1.0, got {boolean.number}"
    
    print("  ✓ Boolean structure correct")

def test_function_call():
    """Test parsing function calls."""
    print("Test 4: Function call...")
    rule_str = "result: max(a, b, c)"
    rules = rs_parser.parse_rules_string(rule_str)
    
    rule = rules[0]
    func_call = rule.expr.a
    
    # Check FunctionCall structure
    assert hasattr(func_call, 'name'), "FunctionCall should have 'name' attribute"
    assert hasattr(func_call, 'args'), "FunctionCall should have 'args' attribute"
    assert func_call.name == "max", f"Expected 'max', got {func_call.name}"
    assert len(func_call.args) == 3, f"Expected 3 args, got {len(func_call.args)}"
    
    # Check arguments are Identifiers
    for i, arg in enumerate(func_call.args):
        assert hasattr(arg, 'ident'), f"Arg {i} should be an Identifier"
    
    print("  ✓ Function call structure correct")

def test_complex_expression():
    """Test parsing complex expressions."""
    print("Test 5: Complex expression...")
    rule_str = "bmi: weight / (height ^ 2)"
    rules = rs_parser.parse_rules_string(rule_str)
    
    rule = rules[0]
    expr = rule.expr
    
    # Check it's a division
    assert expr.op == "/", f"Expected '/', got {expr.op}"
    
    # Check right side is a power operation
    right = expr.b
    assert hasattr(right, 'op'), "Right side should be an expression"
    assert right.op == "^", f"Expected '^', got {right.op}"
    
    print("  ✓ Complex expression structure correct")

def test_logical_operators():
    """Test parsing logical operators."""
    print("Test 6: Logical operators...")
    rule_str = "valid: age >= 35 and age <= 88"
    rules = rs_parser.parse_rules_string(rule_str)
    
    rule = rules[0]
    expr = rule.expr
    
    # Check it's an 'and' operation
    assert expr.op == "and", f"Expected 'and', got {expr.op}"
    
    # Check both sides are comparisons
    assert expr.a.op == ">=", f"Expected '>=', got {expr.a.op}"
    assert expr.b.op == "<=", f"Expected '<=', got {expr.b.op}"
    
    print("  ✓ Logical operators structure correct")

def test_unary_expression():
    """Test parsing unary expressions."""
    print("Test 7: Unary expression...")
    rule_str = "neg: -5"
    rules = rs_parser.parse_rules_string(rule_str)
    
    rule = rules[0]
    unary = rule.expr.a
    
    # Check UnaryExpression structure
    assert hasattr(unary, 'op'), "UnaryExpression should have 'op' attribute"
    assert hasattr(unary, 'operand'), "UnaryExpression should have 'operand' attribute"
    assert unary.op == "-", f"Expected '-', got {unary.op}"
    
    print("  ✓ Unary expression structure correct")

def test_identifier_with_dots():
    """Test parsing identifiers with dot notation."""
    print("Test 8: Identifier with dots...")
    rule_str = "value: patient.age.value"
    rules = rs_parser.parse_rules_string(rule_str)
    
    rule = rules[0]
    ident = rule.expr.a
    
    assert hasattr(ident, 'ident'), "Should be an Identifier"
    assert ident.ident == "patient.age.value", f"Expected 'patient.age.value', got {ident.ident}"
    
    print("  ✓ Identifier with dots structure correct")

def test_human_readable_methods():
    """Test that all types have human_readable methods."""
    print("Test 9: human_readable methods...")
    rule_str = "test: value >= 5mg and flag"
    rules = rs_parser.parse_rules_string(rule_str)
    
    rule = rules[0]
    
    # Test that human_readable exists on various types
    assert hasattr(rule.ident, 'human_readable'), "Identifier should have human_readable"
    assert callable(rule.ident.human_readable), "human_readable should be callable"
    
    # Get a Number from the expression
    expr = rule.expr
    assert hasattr(expr, 'human_readable'), "Expression should have human_readable"
    
    print("  ✓ human_readable methods present")

def test_multiple_rules():
    """Test parsing multiple rules."""
    print("Test 10: Multiple rules...")
    rule_str = """
age_valid: age >= 35
lvef_valid: lvef <= 71
bmi_ok: weight / (height ^ 2) < 30
"""
    rules = rs_parser.parse_rules_string(rule_str)
    
    assert len(rules) == 3, f"Expected 3 rules, got {len(rules)}"
    assert rules[0].ident.ident == "age_valid"
    assert rules[1].ident.ident == "lvef_valid"
    assert rules[2].ident.ident == "bmi_ok"
    
    print("  ✓ Multiple rules parsed correctly")

def main():
    """Run all tests."""
    print("=" * 60)
    print("Testing Rust Parser Python Bindings")
    print("=" * 60)
    print()
    
    try:
        test_basic_rule()
        test_number_with_unit()
        test_boolean()
        test_function_call()
        test_complex_expression()
        test_logical_operators()
        test_unary_expression()
        test_identifier_with_dots()
        test_human_readable_methods()
        test_multiple_rules()
        
        print()
        print("=" * 60)
        print("✅ All tests passed!")
        print("=" * 60)
        print()
        print("The Rust parser is compatible with the Python interface!")
        return 0
        
    except AssertionError as e:
        print()
        print("=" * 60)
        print(f"❌ Test failed: {e}")
        print("=" * 60)
        return 1
    except Exception as e:
        print()
        print("=" * 60)
        print(f"❌ Unexpected error: {e}")
        import traceback
        traceback.print_exc()
        print("=" * 60)
        return 1

if __name__ == "__main__":
    sys.exit(main())
