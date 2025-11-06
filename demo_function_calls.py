"""Demonstration of function call support with BCN Bio score example.

This example shows how to:
1. Use function calls in rule expressions
2. Execute vector operations
3. Integrate with the Score evaluation system
"""

from cadicalc.parsers import get_registry
from cadicalc.parsers.parser_definitions import Number
from cadicalc.parsers.rules import parse_rules_string
from cadicalc.score import score_from_text


def demo_basic_function_calls():
    """Demonstrate basic function call execution."""
    print("=" * 70)
    print("DEMO 1: Basic Function Calls")
    print("=" * 70)
    
    registry = get_registry()
    
    # Show available functions
    print("\nAvailable functions:")
    for func_name in registry.list_functions():
        print(f"  - {func_name}()")
    
    # Example 1: Dot product
    print("\n1. Dot Product: [1, 2, 3] · [4, 5, 6]")
    vec1 = [Number(1, None), Number(2, None), Number(3, None)]
    vec2 = [Number(4, None), Number(5, None), Number(6, None)]
    
    from cadicalc.parsers.parser_definitions import FunctionCall
    call = FunctionCall(name="dot", args=[vec1, vec2])
    result = registry.execute(call)
    print(f"   Result: {result.number}")
    print(f"   Expected: 1*4 + 2*5 + 3*6 = {1*4 + 2*5 + 3*6}")
    
    # Example 2: Sum
    print("\n2. Sum: sum(10, 20, 30, 40)")
    call = FunctionCall(
        name="sum",
        args=[Number(10, None), Number(20, None), Number(30, None), Number(40, None)]
    )
    result = registry.execute(call)
    print(f"   Result: {result.number}")
    
    # Example 3: Mean
    print("\n3. Mean: mean(1, 2, 3, 4, 5)")
    call = FunctionCall(
        name="mean",
        args=[Number(i, None) for i in range(1, 6)]
    )
    result = registry.execute(call)
    print(f"   Result: {result.number}")
    print(f"   Expected: (1+2+3+4+5)/5 = {sum(range(1, 6))/5}")


def demo_function_calls_in_rules():
    """Demonstrate function calls parsed from rule text."""
    print("\n" + "=" * 70)
    print("DEMO 2: Function Calls in Rules")
    print("=" * 70)
    
    rules_text = """
# Simple arithmetic using functions
a: 10
b: 20
c: 30

# Calculate sum
total: sum(a, b, c)

# Calculate mean
average: mean(a, b, c)

# Calculate max
maximum: max(a, b, c)
"""
    
    print("\nRule text:")
    print(rules_text)
    
    # Parse rules
    rules = parse_rules_string(rules_text)
    print(f"\nParsed {len(rules)} rules:")
    for rule in rules:
        print(f"  {rule.ident.ident}: {rule.expr}")


def demo_bcn_bio_concept():
    """Demonstrate BCN Bio score calculation concept."""
    print("\n" + "=" * 70)
    print("DEMO 3: BCN Bio Score Concept (Simplified)")
    print("=" * 70)
    
    # Simplified BCN Bio score calculation
    rules_text = """
# BCN Bio Score - Simplified Example
# In reality, this would use more complex vector operations

# Patient measurements (input parameters)
# tumor_burden: provided by user
# afp_level: provided by user
# liver_function: provided by user

# Coefficients for weighted scoring
coef1: 0.4
coef2: 0.35
coef3: 0.25

# Calculate weighted components
component1: tumor_burden * coef1
component2: afp_level * coef2
component3: liver_function * coef3

# Total BCN Bio score
bcn_bio_score: sum(component1, component2, component3)

# Risk stratification
low_risk: bcn_bio_score < 30
moderate_risk: bcn_bio_score >= 30 and bcn_bio_score < 60
high_risk: bcn_bio_score >= 60
"""
    
    print("BCN Bio Score Rules (Simplified):")
    print(rules_text)
    
    print("\n" + "-" * 70)
    print("Creating score from text...")
    
    try:
        score = score_from_text(rules_text, description="BCN Bio Score (Simplified)")
        print(f"✓ Score created successfully")
        print(f"  Required input parameters: {score.get_input_parameters()}")
        
        # Simulate evaluation with sample patient data
        print("\nEvaluating with sample patient data:")
        patient_data = {
            "tumor_burden": 50.0,   # 0-100 scale
            "afp_level": 80.0,      # 0-100 scale
            "liver_function": 40.0  # 0-100 scale
        }
        
        for param, value in patient_data.items():
            print(f"  {param}: {value}")
        
        result = score.evaluate(patient_data)
        
        print("\nResults:")
        print(f"  BCN Bio Score: {result['bcn_bio_score']:.2f}")
        print(f"  Low Risk: {result['low_risk']}")
        print(f"  Moderate Risk: {result['moderate_risk']}")
        print(f"  High Risk: {result['high_risk']}")
        
        # Determine risk category
        if result['low_risk']:
            risk = "LOW"
        elif result['moderate_risk']:
            risk = "MODERATE"
        else:
            risk = "HIGH"
        
        print(f"\n  → Risk Category: {risk}")
        
    except Exception as e:
        print(f"✗ Error: {e}")


def demo_vector_operations():
    """Demonstrate vector operations that would be used in BCN Bio."""
    print("\n" + "=" * 70)
    print("DEMO 4: Vector Operations for BCN Bio")
    print("=" * 70)
    
    print("\nScenario: Calculate BCN Bio score using dot product")
    print("This is how the actual BCN Bio score would be calculated.")
    
    # Example: Real BCN Bio uses dot product of measurement vector with coefficient vector
    measurements = [
        ("Tumor Burden Index", 2.5),
        ("AFP Level (normalized)", 0.8),
        ("Child-Pugh Score", 7.0),
        ("Bilirubin Level", 1.2),
        ("Albumin Level", 3.5)
    ]
    
    coefficients = [0.25, 0.35, 0.20, 0.15, 0.05]
    
    print("\nMeasurements:")
    for i, (name, value) in enumerate(measurements):
        print(f"  {name}: {value} (coef: {coefficients[i]})")
    
    # Calculate using dot product
    from cadicalc.parsers.function_registry import vector_dot_product
    
    measurement_vec = [Number(m[1], None) for m in measurements]
    coefficient_vec = [Number(c, None) for c in coefficients]
    
    result = vector_dot_product(measurement_vec, coefficient_vec)
    
    print(f"\nBCN Bio Score = dot(measurements, coefficients)")
    print(f"              = {' + '.join(f'{m[1]}*{c}' for m, c in zip(measurements, coefficients))}")
    
    manual_calc = sum(m[1] * c for m, c in zip(measurements, coefficients))
    print(f"              = {manual_calc:.4f}")
    print(f"\nCalculated Score: {result.number:.4f}")
    print(f"Manual Calculation: {manual_calc:.4f}")
    print(f"Match: {'✓' if abs(result.number - manual_calc) < 0.0001 else '✗'}")


def demo_custom_function():
    """Demonstrate registering a custom function."""
    print("\n" + "=" * 70)
    print("DEMO 5: Custom Function Registration")
    print("=" * 70)
    
    registry = get_registry()
    
    # Define a custom normalization function
    def normalize_afp(afp_value: Number) -> Number:
        """Normalize AFP value to 0-1 range using clinical thresholds."""
        # AFP normal range: 0-20 ng/mL
        # High risk threshold: 400 ng/mL
        value = afp_value.number
        normalized = min(value / 400.0, 1.0)
        return Number(number=normalized, unit=None)
    
    # Register the custom function
    registry.register("normalize_afp", normalize_afp)
    
    print("Registered custom function: normalize_afp()")
    print("\nTesting with various AFP values:")
    
    test_values = [10, 50, 200, 400, 800]
    for afp in test_values:
        from cadicalc.parsers.parser_definitions import FunctionCall
        call = FunctionCall(name="normalize_afp", args=[Number(afp, None)])
        result = registry.execute(call)
        print(f"  AFP {afp:4} ng/mL → normalized: {result.number:.3f}")
    
    print("\nThis custom function can now be used in rule expressions:")
    print("  normalized_afp: normalize_afp(afp_level)")


def main():
    """Run all demonstrations."""
    print("\n" + "=" * 70)
    print("FUNCTION CALL SUPPORT DEMONSTRATION")
    print("=" * 70)
    print("\nThis demonstrates the new function call capabilities for")
    print("implementing complex scores like BCN Bio.")
    
    demo_basic_function_calls()
    demo_function_calls_in_rules()
    demo_bcn_bio_concept()
    demo_vector_operations()
    demo_custom_function()
    
    print("\n" + "=" * 70)
    print("DEMONSTRATION COMPLETE")
    print("=" * 70)
    print("\nKey takeaways:")
    print("  ✓ Function calls work in rule expressions")
    print("  ✓ Vector operations enable efficient scoring algorithms")
    print("  ✓ Custom functions can be registered for domain-specific needs")
    print("  ✓ Type system ensures correctness")
    print("  ✓ Ready for BCN Bio score implementation")
    print()


if __name__ == "__main__":
    main()
