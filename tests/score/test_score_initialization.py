"""Tests for Score initialization."""

import pytest

from cadicalc.score.core import score_from_text


def test_score_initialization_with_valid_text():
    """Test initializing a score with valid text."""
    text = "age_valid: age >= 18 and age <= 100"
    score = score_from_text(text)
    assert score is not None
    assert score.description is None


def test_score_initialization_with_invalid_text():
    """Test initializing a score with invalid text."""
    text = "invalid_rule: age >> 100"
    with pytest.raises(ValueError):
        score_from_text(text)


def test_score_initialization_with_description():
    """Test initializing a score with a description."""
    text = "age_valid: age >= 18 and age <= 100"
    description = "Age validation rule"
    score = score_from_text(text, description=description)
    assert score.description == description
