"""Tests for Score parsing and validation."""

import pytest

from cadicalc.score.core import score_from_text

# Dummy rules for testing
DUMMY_RULES = """
age_valid: age >= 18 and age <= 100
systolic_bp_valid: systolic_bp >= 80 and systolic_bp <= 250
"""


@pytest.mark.parametrize(
    "text, description",
    [
        (DUMMY_RULES, "Dummy rules for testing"),
    ],
)
def test_score_initialization(text, description):
    """Test initialization of Score object."""
    score = score_from_text(text, description)
    assert score.description == description
    assert len(score.required_parameters) > 0
    assert len(score.functions) > 0


@pytest.mark.parametrize(
    "text",
    [
        "missing_colon age >= 18",  # Missing colon
        "",  # Empty string
        ":",  # Just a colon
        "   ",  # Only whitespace
        "invalid: ( ( (",  # Unmatched parentheses
        "invalid: (",  # Unclosed parenthesis
    ],
)
def test_score_validation(text):
    """Test validation of Score object with invalid syntax."""
    with pytest.raises((ValueError, Exception)):  # Catch parsing errors
        score_from_text(text)


@pytest.mark.parametrize(
    "file_path",
    [
        "resources/data/scores/bcn_bio_rules.txt",
        "resources/data/scores/chads_vasc_rules.txt",
        "resources/data/scores/smart_reach_rules.txt",
        "resources/data/scores/smart_rules.txt",
    ],
)
def test_score_parsing_from_production_files(file_path):
    """Test parsing of production score files."""
    with open(file_path, "r") as f:
        text = f.read()
    score = score_from_text(text)
    assert len(score.required_parameters) > 0
    assert len(score.functions) > 0


@pytest.mark.parametrize(
    "text, context, expected",
    [
        # Simple valid cases
        ("age: (age >= 18) and (age <= 100)\n", {"age": 25}, True),
        ("bp: (bp >= 80) and (bp <= 250)\n", {"bp": 120}, True),
        ("bp: 80 <= bp <= 250\n", {"bp": 300}, False),
        # Edge cases
        ("age_min: (age_min >= 18) and (age_min <= 100)\n", {"age_min": 18}, True),
        ("age_max: (age_max >= 18) and (age_max <= 100)\n", {"age_max": 100}, True),
        (
            "age_below_min: (age_below_min >= 18) and (age_below_min <= 100)\n",
            {"age_below_min": 17},
            False,
        ),
        (
            "age_above_max: (age_above_max >= 18) and (age_above_max <= 100)\n",
            {"age_above_max": 101},
            False,
        ),
        # Mixed logical operators
        (
            "age_or_special: (age_or_special >= 18) and (age_or_special <= 100) or (age_or_special == 150)\n",
            {"age_or_special": 150},
            True,
        ),
        (
            "age_valid: (age_valid >= 18) and (age_valid <= 100) or (age_valid == 150)\n",
            {"age_valid": 50},
            True,
        ),
        (
            "age_invalid: (age_invalid >= 18) and (age_invalid <= 100) or (age_invalid == 150)\n",
            {"age_invalid": 200},
            False,
        ),
        # Nested conditions
        (
            "even_age: ((even_age >= 18) and (even_age <= 100)) and (even_age % 2 == 0)\n",
            {"even_age": 50},
            True,
        ),
        (
            "odd_age: ((odd_age >= 18) and (odd_age <= 100)) and (odd_age % 2 == 0)\n",
            {"odd_age": 51},
            False,
        ),
        (
            "age_too_high: ((age_too_high >= 18) and (age_too_high <= 100)) and (age_too_high % 2 == 0)\n",
            {"age_too_high": 101},
            False,
        ),
        # Multiple parameters
        ("result: (age >= 18) and (bp <= 50)\n", {"age": 25, "bp": 40}, True),
        ("result: (age >= 18) and (bp <= 50)\n", {"age": 25, "bp": 60}, False),
        (
            "result: (age >= 18) and (bp <= 50)\n",
            {"age": 17, "bp": 40},
            False,
        ),  # Complex expressions
        (
            "sum_diff: (value1 + value2 >= 100) and (value1 - value2 <= 50)\n",
            {"value1": 70, "value2": 30},
            True,
        ),
        (
            "sum_diff: (value1 + value2 >= 100) and (value1 - value2 <= 50)\n",
            {"value1": 70, "value2": 40},
            True,
        ),
        (
            "sum_diff: (value1 + value2 >= 100) and (value1 - value2 <= 50)\n",
            {"value1": 50, "value2": 50},
            True,
        ),
        # Edge cases with zero and negatives
        ("zero_min: (zero_min >= 0) and (zero_min <= 10)\n", {"zero_min": 0}, True),
        ("max_value: (max_value >= 0) and (max_value <= 10)\n", {"max_value": 10}, True),
        ("negative: (negative >= 0) and (negative <= 10)\n", {"negative": -1}, False),
        ("above_limit: (above_limit >= 0) and (above_limit <= 10)\n", {"above_limit": 11}, False),
        # Floating-point numbers
        ("decimal: (decimal >= 0.5) and (decimal <= 1.5)\n", {"decimal": 1.0}, True),
        (
            "decimal_low: (decimal_low >= 0.5) and (decimal_low <= 1.5)\n",
            {"decimal_low": 0.4},
            False,
        ),
        (
            "decimal_high: (decimal_high >= 0.5) and (decimal_high <= 1.5)\n",
            {"decimal_high": 1.6},
            False,
        ),
        # Invalid context
        (
            "missing_param: (missing_param >= 18) and (missing_param <= 100)\n",
            {},
            ValueError("Missing parameters for rule missing_param: ['missing_param']"),
        ),
        (
            "wrong_param: (wrong_param >= 18) and (wrong_param <= 100)\n",
            {"other_param": 50},
            ValueError("Missing parameters for rule wrong_param: ['wrong_param']"),
        ),
    ],
)
def test_score_application(text: str, context: dict, expected: bool) -> None:
    """Test application of Score object."""
    score = score_from_text(text)
    try:
        result = score.evaluate(context)
        rule_name = text.split(":", 1)[0].strip()
        assert result[rule_name].value is expected
    except ValueError as e:
        if isinstance(expected, ValueError):
            assert str(e) == str(expected)
        else:
            pytest.fail(f"Unexpected ValueError: {e}")
