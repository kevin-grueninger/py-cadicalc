import parsec
import pytest

from cadicalc.rules import RangeRule


def test_parse_number():
    parser = RangeRule.parse_number()
    assert parser.parse_strict("123") == 123
    assert parser.parse_strict("-456") == -456

    with pytest.raises(parsec.ParseError):
        parser.parse_strict("abc")


def test_parse_rule():
    parser = RangeRule.parse_rule()
    assert parser.parse_strict("0 < 50 < 100") == (0, 50, 100)
    assert parser.parse_strict("-10 < 0 < 10") == (-10, 0, 10)

    with pytest.raises(parsec.ParseError):
        parser.parse_strict("invalid")

    with pytest.raises(parsec.ParseError):
        parser.parse_strict("0 > 50 < 100")


def test_create_validator():
    validator = RangeRule.create_validator(0, 50, 100)

    assert validator(25) == True
    assert validator(75) == True
    assert validator(0) == False
    assert validator(100) == False
    assert validator(-1) == False
    assert validator(101) == False
    assert validator("invalid") == False


def test_parse_complete_rule():
    rule = RangeRule.parse("0 < 50 < 100")

    assert rule[0] == "range"
    assert callable(rule[1])
    assert rule[2] == "Value must be between 0 and 100"

    # Test the validator function
    validator = rule[1]
    assert validator(25) == True
    assert validator(75) == True
    assert validator(0) == False
    assert validator(100) == False


def test_parse_invalid_rule():
    with pytest.raises(ValueError):
        RangeRule.parse("invalid rule")

    with pytest.raises(ValueError):
        RangeRule.parse("0 > 50 < 100")
