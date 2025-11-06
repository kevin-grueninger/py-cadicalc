"""
Test script to verify the PyO3 Python bindings for the Rust parser.

This script tests parsing rules using the rs_parser module.
"""

import sys
sys.path.insert(0, "target/release")

try:
    import rs_parser
    
    # Test parsing a simple rule
    test_rule = "age_valid: age >= 35 and age <= 88"
    
    print("Testing rs_parser module...")
    print(f"Input: {test_rule}")
    print()
    
    rules = rs_parser.parse_rules_string(test_rule)
    
    print(f"Parsed {len(rules)} rule(s):")
    for rule in rules:
        print(f"  {rule}")
        print(f"  Type: {type(rule)}")
        print(f"  Identifier: {rule.ident}")
        print(f"  Expression: {rule.expr}")
        print()
    
    # Test parsing multiple rules
    multi_rules = """
# Comment line
age_valid: age >= 35 and age <= 88

lvef_valid: lvef >= 10 and lvef <= 71

bmi_valid: weight / (height ^ 2) < 30
"""
    
    print("Testing multiple rules...")
    rules = rs_parser.parse_rules_string(multi_rules)
    print(f"Parsed {len(rules)} rules:")
    for i, rule in enumerate(rules, 1):
        print(f"  {i}. {rule}")
    print()
    
    # Test parsing with units
    unit_rule = "dose_valid: dose >= 2.5mg and dose <= 10mg"
    print(f"Testing units: {unit_rule}")
    rules = rs_parser.parse_rules_string(unit_rule)
    for rule in rules:
        print(f"  {rule}")
    print()
    
    # Test function calls
    func_rule = "score: max(value1, value2, value3)"
    print(f"Testing function calls: {func_rule}")
    rules = rs_parser.parse_rules_string(func_rule)
    for rule in rules:
        print(f"  {rule}")
        print(f"  Expression type: {type(rule.expr.a)}")
        print(f"  Function name: {rule.expr.a.name}")
        print(f"  Function args: {rule.expr.a.args}")
    print()
    
    print("✅ All tests passed!")
    
except ImportError as e:
    print(f"❌ Failed to import rs_parser: {e}")
    print("Make sure to build the module first with: cargo build --release")
    sys.exit(1)
except Exception as e:
    print(f"❌ Test failed: {e}")
    import traceback
    traceback.print_exc()
    sys.exit(1)
