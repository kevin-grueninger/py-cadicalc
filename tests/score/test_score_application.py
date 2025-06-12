"""Tests for Score application."""

from cadicalc.score.core import PackedRuleFunction, apply_rules


def _make_rule_function(identifier, condition, params):
    """Helper function to create a rule function."""
    return PackedRuleFunction(
        identifier=identifier, function=lambda **params: condition(**params), parameters=params
    )


def test_apply_rules_with_production_scores():
    """Test applying production scores with valid parameters."""
    rules = {
        "age_valid": _make_rule_function(
            "age_valid", lambda **params: params["age"] >= 35 and params["age"] <= 88, ["age"]
        ),
        "lvef_valid": _make_rule_function(
            "lvef_valid", lambda **params: params["lvef"] >= 10 and params["lvef"] <= 71, ["lvef"]
        ),
    }
    parameters = {"age": 50, "lvef": 60}
    state = apply_rules(rules, parameters)
    assert state["age_valid"] is True
    assert state["lvef_valid"] is True


def test_apply_rules_with_invalid_production_scores():
    """Test applying production scores with invalid parameters."""
    rules = {
        "age_valid": _make_rule_function(
            "age_valid", lambda **params: params["age"] >= 35 and params["age"] <= 88, ["age"]
        ),
        "lvef_valid": _make_rule_function(
            "lvef_valid", lambda **params: params["lvef"] >= 10 and params["lvef"] <= 71, ["lvef"]
        ),
    }
    parameters = {"age": 90, "lvef": 5}
    state = apply_rules(rules, parameters)
    assert state["age_valid"] is False
    assert state["lvef_valid"] is False


def test_apply_rules_with_edge_case_production_scores():
    """Test applying production scores with edge case parameters."""
    rules = {
        "age_valid": _make_rule_function(
            "age_valid", lambda **params: params["age"] >= 35 and params["age"] <= 88, ["age"]
        ),
        "lvef_valid": _make_rule_function(
            "lvef_valid", lambda **params: params["lvef"] >= 10 and params["lvef"] <= 71, ["lvef"]
        ),
    }
    parameters = {"age": 35, "lvef": 71}
    state = apply_rules(rules, parameters)
    assert state["age_valid"] is True
    assert state["lvef_valid"] is True
