"""Test the new mathematical functions in the function registry."""

import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent))

from cadicalc.parsers.function_registry import get_registry
from cadicalc.parsers.parser_definitions import Number
import math

def test_exp():
    """Test exp() function."""
    registry = get_registry()
    from cadicalc.parsers.parser_definitions import FunctionCall
    
    # Test exp(0) = 1
    result = registry.execute(FunctionCall(name="exp", args=[Number(number=0, unit=None)]))
    assert abs(result.number - 1.0) < 0.0001, f"exp(0) should be 1, got {result.number}"
    print(f"✓ exp(0) = {result.number}")
    
    # Test exp(1) = e ≈ 2.718
    result = registry.execute(FunctionCall(name="exp", args=[Number(number=1, unit=None)]))
    assert abs(result.number - math.e) < 0.0001, f"exp(1) should be {math.e}, got {result.number}"
    print(f"✓ exp(1) = {result.number}")
    
    # Test exp(2) ≈ 7.389
    result = registry.execute(FunctionCall(name="exp", args=[Number(number=2, unit=None)]))
    expected = math.exp(2)
    assert abs(result.number - expected) < 0.0001, f"exp(2) should be {expected}, got {result.number}"
    print(f"✓ exp(2) = {result.number}")


def test_log():
    """Test log() function."""
    registry = get_registry()
    from cadicalc.parsers.parser_definitions import FunctionCall
    
    # Test log(1) = 0
    result = registry.execute(FunctionCall(name="log", args=[Number(number=1, unit=None)]))
    assert abs(result.number - 0.0) < 0.0001, f"log(1) should be 0, got {result.number}"
    print(f"✓ log(1) = {result.number}")
    
    # Test log(e) = 1
    result = registry.execute(FunctionCall(name="log", args=[Number(number=math.e, unit=None)]))
    assert abs(result.number - 1.0) < 0.0001, f"log(e) should be 1, got {result.number}"
    print(f"✓ log(e) = {result.number}")
    
    # Test log(10) ≈ 2.302
    result = registry.execute(FunctionCall(name="log", args=[Number(number=10, unit=None)]))
    expected = math.log(10)
    assert abs(result.number - expected) < 0.0001, f"log(10) should be {expected}, got {result.number}"
    print(f"✓ log(10) = {result.number}")


def test_pow():
    """Test pow() function."""
    registry = get_registry()
    from cadicalc.parsers.parser_definitions import FunctionCall
    
    # Test pow(2, 3) = 8
    result = registry.execute(FunctionCall(name="pow", args=[
        Number(number=2, unit=None),
        Number(number=3, unit=None)
    ]))
    assert abs(result.number - 8.0) < 0.0001, f"pow(2, 3) should be 8, got {result.number}"
    print(f"✓ pow(2, 3) = {result.number}")
    
    # Test pow(10, 2) = 100
    result = registry.execute(FunctionCall(name="pow", args=[
        Number(number=10, unit=None),
        Number(number=2, unit=None)
    ]))
    assert abs(result.number - 100.0) < 0.0001, f"pow(10, 2) should be 100, got {result.number}"
    print(f"✓ pow(10, 2) = {result.number}")
    
    # Test pow(4, 0.5) = 2
    result = registry.execute(FunctionCall(name="pow", args=[
        Number(number=4, unit=None),
        Number(number=0.5, unit=None)
    ]))
    assert abs(result.number - 2.0) < 0.0001, f"pow(4, 0.5) should be 2, got {result.number}"
    print(f"✓ pow(4, 0.5) = {result.number}")


def test_sqrt():
    """Test sqrt() function."""
    registry = get_registry()
    from cadicalc.parsers.parser_definitions import FunctionCall
    
    # Test sqrt(4) = 2
    result = registry.execute(FunctionCall(name="sqrt", args=[Number(number=4, unit=None)]))
    assert abs(result.number - 2.0) < 0.0001, f"sqrt(4) should be 2, got {result.number}"
    print(f"✓ sqrt(4) = {result.number}")
    
    # Test sqrt(9) = 3
    result = registry.execute(FunctionCall(name="sqrt", args=[Number(number=9, unit=None)]))
    assert abs(result.number - 3.0) < 0.0001, f"sqrt(9) should be 3, got {result.number}"
    print(f"✓ sqrt(9) = {result.number}")
    
    # Test sqrt(2) ≈ 1.414
    result = registry.execute(FunctionCall(name="sqrt", args=[Number(number=2, unit=None)]))
    expected = math.sqrt(2)
    assert abs(result.number - expected) < 0.0001, f"sqrt(2) should be {expected}, got {result.number}"
    print(f"✓ sqrt(2) = {result.number}")


def test_bcn_bio_formula_components():
    """Test that the BCN Bio formula components work together."""
    registry = get_registry()
    from cadicalc.parsers.parser_definitions import FunctionCall
    
    print("\n" + "="*70)
    print("Testing BCN Bio Formula Components")
    print("="*70)
    
    # Simulate: vector_sum = 4.0, intercept = -2.062
    vector_sum = 4.0
    intercept = -2.062
    surv_estimate = 0.94255165
    
    print(f"\nInput values:")
    print(f"  vector_sum: {vector_sum}")
    print(f"  intercept: {intercept}")
    print(f"  surv_estimate: {surv_estimate}")
    
    # Step 1: Calculate exponent = exp(vector_sum - intercept)
    exponent_arg = vector_sum - intercept
    print(f"\nStep 1: exponent_value = exp({vector_sum} - ({intercept}))")
    print(f"       = exp({exponent_arg})")
    
    exponent_result = registry.execute(FunctionCall(
        name="exp",
        args=[Number(number=exponent_arg, unit=None)]
    ))
    print(f"       = {exponent_result.number}")
    
    # Step 2: Calculate survival = surv_estimate ^ exponent
    print(f"\nStep 2: survival_probability = pow({surv_estimate}, {exponent_result.number})")
    
    survival_result = registry.execute(FunctionCall(
        name="pow",
        args=[
            Number(number=surv_estimate, unit=None),
            Number(number=exponent_result.number, unit=None)
        ]
    ))
    print(f"       = {survival_result.number}")
    
    # Step 3: Calculate mortality = 1 - survival
    mortality_risk = 1 - survival_result.number
    print(f"\nStep 3: mortality_risk = 1 - {survival_result.number}")
    print(f"       = {mortality_risk}")
    
    # Step 4: Convert to percentage
    score = mortality_risk * 100
    print(f"\nStep 4: score = {mortality_risk} * 100")
    print(f"       = {score:.2f}%")
    
    print(f"\nFinal BCN Bio Score: {score:.2f}%")
    print("="*70)


if __name__ == "__main__":
    print("Testing Mathematical Functions")
    print("="*70)
    
    print("\nTesting exp()...")
    test_exp()
    
    print("\nTesting log()...")
    test_log()
    
    print("\nTesting pow()...")
    test_pow()
    
    print("\nTesting sqrt()...")
    test_sqrt()
    
    test_bcn_bio_formula_components()
    
    print("\n" + "="*70)
    print("✓ All mathematical function tests passed!")
    print("="*70)
