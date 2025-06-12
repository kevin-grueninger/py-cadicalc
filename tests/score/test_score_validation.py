"""Tests for Score validation."""

import pytest

from cadicalc.parsers.parser_definitions import PackedRuleFunction
from cadicalc.score.core import apply_rules


def _make_rule_function(identifier: str, condition, params: list[str]) -> PackedRuleFunction:
    """Helper function to create a PackedRuleFunction."""

    def rule_function(**kwargs):
        # Extract only the parameters we need
        filtered_params = {k: v for k, v in kwargs.items() if k in params}
        return condition(filtered_params)

    return PackedRuleFunction(identifier=identifier, function=rule_function, parameters=params)


def test_apply_rules_with_valid_parameters():
    """Test applying rules with valid parameters."""
    rules = {
        "age_valid": _make_rule_function(
            "age_valid", lambda params: params["age"] >= 18 and params["age"] <= 100, ["age"]
        ),
        "sodium_valid": _make_rule_function(
            "sodium_valid",
            lambda params: params["sodium"] >= 130 and params["sodium"] <= 147,
            ["sodium"],
        ),
    }
    parameters = {"age": 25, "sodium": 135}
    state = apply_rules(rules, parameters)
    assert state["age_valid"] is True
    assert state["sodium_valid"] is True


def test_apply_rules_with_invalid_parameters():
    """Test applying rules with invalid parameters."""
    rules = {
        "age_valid": _make_rule_function(
            "age_valid", lambda params: params["age"] >= 18 and params["age"] <= 100, ["age"]
        ),
        "sodium_valid": _make_rule_function(
            "sodium_valid",
            lambda params: params["sodium"] >= 130 and params["sodium"] <= 147,
            ["sodium"],
        ),
    }
    parameters = {"age": 15, "sodium": 120}
    state = apply_rules(rules, parameters)
    assert state["age_valid"] is False
    assert state["sodium_valid"] is False


def test_apply_rules_with_missing_parameters():
    """Test applying rules with missing parameters."""
    rules = {
        "age_valid": _make_rule_function(
            "age_valid", lambda params: params["age"] >= 18 and params["age"] <= 100, ["age"]
        ),
    }
    parameters = {}
    with pytest.raises(ValueError, match="Missing parameters for rule age_valid"):
        apply_rules(rules, parameters)


def test_apply_rules_with_multiple_parameters():
    """Test applying rules that require multiple parameters."""
    rules = {
        "bmi_valid": _make_rule_function(
            "bmi_valid",
            lambda params: 18.5 <= (params["weight"] / (params["height"] / 100) ** 2) <= 30,
            ["weight", "height"],
        ),
    }
    parameters = {"weight": 70, "height": 175}
    state = apply_rules(rules, parameters)
    assert state["bmi_valid"] is True


def test_apply_rules_with_complex_conditions():
    """Test applying rules with complex logical conditions."""
    rules = {
        "adult_with_valid_bp": _make_rule_function(
            "adult_with_valid_bp",
            lambda params: (params["age"] >= 18) and (80 <= params["systolic_bp"] <= 180),
            ["age", "systolic_bp"],
        ),
    }
    parameters = {"age": 25, "systolic_bp": 120}
    state = apply_rules(rules, parameters)
    assert state["adult_with_valid_bp"] is True

    # Test with invalid parameters
    parameters = {"age": 25, "systolic_bp": 200}
    state = apply_rules(rules, parameters)
    assert state["adult_with_valid_bp"] is False
