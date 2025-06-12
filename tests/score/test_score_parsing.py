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
        ("a: (a >= 18) and (a <= 100)\n", {"a": 25}, True),
        ("a: (a >= 80) and (a <= 250)\n", {"a": 120}, True),
        ("a: 80 <= a <= 250\n", {"a": 300}, False),
        # Edge cases
        ("a: (a >= 18) and (a <= 100)\n", {"a": 18}, True),
        ("a: (a >= 18) and (a <= 100)\n", {"a": 100}, True),
        ("a: (a >= 18) and (a <= 100)\n", {"a": 17}, False),
        ("a: (a >= 18) and (a <= 100)\n", {"a": 101}, False),
        # Mixed logical operators
        ("a: (a >= 18) and (a <= 100) or (a == 150)\n", {"a": 150}, True),
        ("a: (a >= 18) and (a <= 100) or (a == 150)\n", {"a": 50}, True),
        ("a: (a >= 18) and (a <= 100) or (a == 150)\n", {"a": 200}, False),
        # Nested conditions
        ("a: ((a >= 18) and (a <= 100)) and (a % 2 == 0)\n", {"a": 50}, True),
        ("a: ((a >= 18) and (a <= 100)) and (a % 2 == 0)\n", {"a": 51}, False),
        ("a: ((a >= 18) and (a <= 100)) and (a % 2 == 0)\n", {"a": 101}, False),
        # Multiple parameters
        ("a: (a >= 18) and (b <= 50)\n", {"a": 25, "b": 40}, True),
        ("a: (a >= 18) and (b <= 50)\n", {"a": 25, "b": 60}, False),
        ("a: (a >= 18) and (b <= 50)\n", {"a": 17, "b": 40}, False),  # Complex expressions
        ("a: (a + b >= 100) and (a - b <= 50)\n", {"a": 70, "b": 30}, True),
        ("a: (a + b >= 100) and (a - b <= 50)\n", {"a": 70, "b": 40}, True),
        ("a: (a + b >= 100) and (a - b <= 50)\n", {"a": 50, "b": 50}, True),
        # Edge cases with zero and negatives
        ("a: (a >= 0) and (a <= 10)\n", {"a": 0}, True),
        ("a: (a >= 0) and (a <= 10)\n", {"a": 10}, True),
        ("a: (a >= 0) and (a <= 10)\n", {"a": -1}, False),
        ("a: (a >= 0) and (a <= 10)\n", {"a": 11}, False),
        # Floating-point numbers
        ("a: (a >= 0.5) and (a <= 1.5)\n", {"a": 1.0}, True),
        ("a: (a >= 0.5) and (a <= 1.5)\n", {"a": 0.4}, False),
        ("a: (a >= 0.5) and (a <= 1.5)\n", {"a": 1.6}, False),
        # Invalid context
        ("a: (a >= 18) and (a <= 100)\n", {}, False),
        ("a: (a >= 18) and (a <= 100)\n", {"b": 50}, False),
    ],
)
def test_score_application(text: str, context: dict, expected: bool) -> None:
    """Test application of Score object."""
    score = score_from_text(text)
    result = score.evaluate(context)
    assert result["a"].value is expected
