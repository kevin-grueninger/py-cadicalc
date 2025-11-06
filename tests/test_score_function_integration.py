"""Integration tests for function calls in score evaluation."""

import pytest

from cadicalc.score import score_from_text


class TestScoreFunctionCallIntegration:
    """Integration tests for function calls in score evaluation."""

    def test_simple_function_in_score(self):
        """Test that a simple function call works in score evaluation."""
        rules_text = """
# Simple score with sum function
a: 10
b: 20
c: 30
total: sum(a, b, c)
"""
        score = score_from_text(rules_text, description="Simple Sum Score")
        result = score.evaluate({})
        
        assert "total" in result
        assert result["total"] == 60.0

    def test_function_with_user_input(self):
        """Test function calls with user-provided parameters."""
        rules_text = """
# Calculate total from user inputs
total: sum(x, y, z)
"""
        score = score_from_text(rules_text, description="User Input Sum")
        result = score.evaluate({"x": 5.0, "y": 15.0, "z": 25.0})
        
        assert result["total"] == 45.0

    def test_nested_function_calls_in_score(self):
        """Test nested function calls in score evaluation."""
        rules_text = """
# Calculate mean of max values
val1: 10
val2: 20
val3: 30
val4: 40
max_val: max(val1, val2, val3, val4)
min_val: min(val1, val2, val3, val4)
average: mean(max_val, min_val)
"""
        score = score_from_text(rules_text, description="Nested Functions")
        result = score.evaluate({})
        
        assert result["max_val"] == 40.0
        assert result["min_val"] == 10.0
        assert result["average"] == 25.0

    def test_function_in_expression(self):
        """Test function calls as part of larger expressions."""
        rules_text = """
# Calculate weighted score
base: 100
bonus: sum(10, 20, 30)
total: base + bonus
"""
        score = score_from_text(rules_text, description="Function in Expression")
        result = score.evaluate({})
        
        assert result["bonus"] == 60.0
        assert result["total"] == 160.0

    def test_multiple_functions_in_expression(self):
        """Test multiple function calls in one expression."""
        rules_text = """
# Calculate range
values_max: max(5, 10, 15, 20)
values_min: min(5, 10, 15, 20)
range_val: values_max - values_min
"""
        score = score_from_text(rules_text, description="Range Calculation")
        result = score.evaluate({})
        
        assert result["values_max"] == 20.0
        assert result["values_min"] == 5.0
        assert result["range_val"] == 15.0

    def test_function_with_computed_arguments(self):
        """Test function calls with arguments that are computed expressions."""
        rules_text = """
# Calculate sum of computed values
a: 5
b: 10
doubled_a: a * 2
doubled_b: b * 2
total: sum(doubled_a, doubled_b)
"""
        score = score_from_text(rules_text, description="Computed Arguments")
        result = score.evaluate({})
        
        assert result["doubled_a"] == 10.0
        assert result["doubled_b"] == 20.0
        assert result["total"] == 30.0

    def test_abs_function_in_score(self):
        """Test abs function in score evaluation."""
        rules_text = """
# Calculate absolute difference
val1: 50
val2: 30
diff: val1 - val2
abs_diff: abs(diff)
"""
        score = score_from_text(rules_text, description="Absolute Value")
        result = score.evaluate({})
        
        assert result["diff"] == 20.0
        assert result["abs_diff"] == 20.0

    def test_round_function_in_score(self):
        """Test round function in score evaluation."""
        rules_text = """
# Round calculation result
val: 3.14159
rounded: round(val, 2)
"""
        score = score_from_text(rules_text, description="Rounding")
        result = score.evaluate({})
        
        assert result["val"] == 3.14159
        assert result["rounded"] == 3.14

    def test_bcn_bio_style_weighted_sum(self):
        """Test BCN Bio style calculation using functions."""
        rules_text = """
# Simplified BCN Bio style score
# Coefficients
coef1: 0.4
coef2: 0.35
coef3: 0.25

# Calculate weighted components
component1: tumor_burden * coef1
component2: afp_level * coef2
component3: liver_function * coef3

# Total score
bcn_bio_score: sum(component1, component2, component3)

# Risk categories
low_risk: bcn_bio_score < 30
moderate_risk: bcn_bio_score >= 30 and bcn_bio_score < 60
high_risk: bcn_bio_score >= 60
"""
        score = score_from_text(rules_text, description="BCN Bio Style")
        
        # Evaluate with sample patient data
        result = score.evaluate({
            "tumor_burden": 50.0,
            "afp_level": 80.0,
            "liver_function": 40.0
        })
        
        # 50*0.4 + 80*0.35 + 40*0.25 = 20 + 28 + 10 = 58
        assert result["component1"] == 20.0
        assert result["component2"] == 28.0
        assert result["component3"] == 10.0
        assert result["bcn_bio_score"] == 58.0
        assert result["low_risk"] is False
        assert result["moderate_risk"] is True
        assert result["high_risk"] is False

    def test_function_with_conditional_logic(self):
        """Test function calls combined with conditional logic."""
        rules_text = """
# Calculate score with threshold check
val1: 10
val2: 20
val3: 30
total: sum(val1, val2, val3)
average: mean(val1, val2, val3)
above_threshold: average > 15
"""
        score = score_from_text(rules_text, description="Conditional with Functions")
        result = score.evaluate({})
        
        assert result["total"] == 60.0
        assert result["average"] == 20.0
        assert result["above_threshold"] is True

    def test_function_call_error_handling(self):
        """Test that function call errors are handled gracefully."""
        rules_text = """
# This will cause an error - unknown function
result: unknown_function(10, 20)
"""
        score = score_from_text(rules_text, description="Unknown Function")
        
        # Should not crash, but the function call won't execute
        result = score.evaluate({})
        
        # The result will be a string representation of the unevaluated function call
        assert "result" in result
        # Since the function isn't executed, it returns the function call object
        # which gets converted to string in _convert_to_native_types
        assert isinstance(result["result"], str)
        assert "unknown_function" in result["result"]

    def test_complex_score_with_multiple_functions(self):
        """Test a complex score using multiple different functions."""
        rules_text = """
# Complex scoring system
base_score: 50

# Patient measurements (inputs)
# measure1, measure2, measure3, measure4

# Calculate statistics
total_measures: sum(measure1, measure2, measure3, measure4)
avg_measure: mean(measure1, measure2, measure3, measure4)
max_measure: max(measure1, measure2, measure3, measure4)
min_measure: min(measure1, measure2, measure3, measure4)

# Calculate range and variance indicators
measure_range: max_measure - min_measure
normalized_range: measure_range / max_measure

# Final score components
range_score: measure_range * 2
average_score: avg_measure * 1.5

# Total final score
final_score: sum(base_score, range_score, average_score)

# Risk assessment
high_variability: measure_range > 50
high_average: avg_measure > 75
risk_flag: high_variability and high_average
"""
        score = score_from_text(rules_text, description="Complex Multi-Function Score")
        
        result = score.evaluate({
            "measure1": 60.0,
            "measure2": 80.0,
            "measure3": 90.0,
            "measure4": 100.0
        })
        
        # Verify calculations
        assert result["total_measures"] == 330.0
        assert result["avg_measure"] == 82.5
        assert result["max_measure"] == 100.0
        assert result["min_measure"] == 60.0
        assert result["measure_range"] == 40.0
        assert result["range_score"] == 80.0
        assert result["average_score"] == 123.75
        assert result["final_score"] == 253.75
        assert result["high_variability"] is False
        assert result["high_average"] is True
        assert result["risk_flag"] is False
