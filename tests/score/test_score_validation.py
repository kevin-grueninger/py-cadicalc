"""Tests for Score validation."""

import pytest

from cadicalc.score.core import apply_rules


def test_apply_rules_with_valid_parameters():
    """Test applying rules with valid parameters."""
    rules = {
        "age_valid": lambda params: params["age"] >= 18 and params["age"] <= 100,
        "sodium_valid": lambda params: params["sodium"] >= 130 and params["sodium"] <= 147,
    }
    parameters = {"age": 25, "sodium": 135}
    state = apply_rules(rules, parameters)
    assert state["age_valid"] is True
    assert state["sodium_valid"] is True


def test_apply_rules_with_invalid_parameters():
    """Test applying rules with invalid parameters."""
    rules = {
        "age_valid": lambda params: params["age"] >= 18 and params["age"] <= 100,
        "sodium_valid": lambda params: params["sodium"] >= 130 and params["sodium"] <= 147,
    }
    parameters = {"age": 15, "sodium": 120}
    state = apply_rules(rules, parameters)
    assert state["age_valid"] is False
    assert state["sodium_valid"] is False


def test_apply_rules_with_missing_parameters():
    """Test applying rules with missing parameters."""
    rules = {
        "age_valid": lambda params: params["age"] >= 18 and params["age"] <= 100,
    }
    parameters = {}
    with pytest.raises(KeyError):
        apply_rules(rules, parameters)
