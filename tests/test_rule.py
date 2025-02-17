from cadicalc.rules import (
    Expression,
    Identifier,
    Number,
    Rule,
    SiUnit,
    TimeUnit,
    digits,
    expression,
    identifier,
    number,
    number_with_unit,
    rule,
    rules,
    rules_to_functions,
    si_prefix,
    si_unit,
    time_unit,
    unit,
)


def test_basic_parsing():
    assert identifier.parse_string("abc")[0] == Identifier("abc")
    assert digits.parse_string("123")[0] == 123.0
    assert si_prefix.parse_string("k")[0] == "k"
    assert isinstance(si_unit.parse_string("kL")[0], SiUnit)
    assert isinstance(time_unit.parse_string("min")[0], TimeUnit)
    assert isinstance(time_unit.parse_string("ns")[0], TimeUnit)
    assert isinstance(unit.parse_string("kL")[0], SiUnit)


def test_number_parsing():
    assert isinstance(number_with_unit.parse_string("123kL")[0], Number)
    assert isinstance(number_with_unit.parse_string("123g")[0], Number)
    assert isinstance(number_with_unit.parse_string("123kg")[0], Number)
    assert number.parse_string("123")[0] == 123.0
    assert isinstance(number.parse_string("123g")[0], Number)
    assert isinstance(number.parse_string("123kg")[0], Number)


def test_expression_parsing():
    assert expression.parse_string("123 + 456")[0] == 579.0
    assert expression.parse_string("123 < 456")[0] is True
    assert expression.parse_string("(123 < 456)")[0] is True
    assert expression.parse_string("123 + 456")[0] == 579.0
    assert expression.parse_string("(123) + (456)")[0] == 579.0
    assert expression.parse_string("123 < 456")[0] is True
    assert isinstance(expression.parse_string("123 < 456g")[0], Expression)
    assert isinstance(expression.parse_string("123 < 456 + 789")[0], Expression)
    assert isinstance(expression.parse_string("123 < (456 + 789)")[0], Expression)


def test_unit_expressions():
    assert isinstance(expression.parse_string("123g < 456g")[0], bool)
    result = expression.parse_string("123m + 456m")[0]
    assert isinstance(result, Number)
    assert result.number == 579.0
    assert isinstance(result.unit, SiUnit)
    assert result.unit.unit == "m"


def test_time_expressions():
    result = expression.parse_string("123s + 456h")[0]
    assert isinstance(result, Number)
    assert isinstance(result.unit, TimeUnit)


def test_rule_parsing():
    assert isinstance(rule.parse_string("abc: 123 < 456")[0], Rule)
    assert isinstance(rule.parse_string("abc: 123 < 456 + 789")[0], Rule)
    assert isinstance(rule.parse_string("abc: 123 < (456 + 789)")[0], Rule)
    assert isinstance(rule.parse_string("abc: (123 < 456) + 789")[0], Rule)


def test_multiple_rules():
    result = rules.parse_string("abc: 123 < 456 * 789\nxyz: 123 < 456 * 789")
    assert len(result) == 2
    assert all(isinstance(r, Rule) for r in result)


def test_validation_rules():
    test_string = """
    weight: 0 < x < 100
    height: 0 < x < 100
    bmi: 10 < x < 200
    """
    parsed_rules = rules.parse_string(test_string)
    functions = rules_to_functions(parsed_rules)

    assert functions["weight"](x=50) is True
    assert functions["height"](x=150) is False
    assert functions["bmi"](x=150) is True


def test_unit_conversion():
    assert expression.parse_string("1kg > 500g")[0] is True
    assert expression.parse_string("1000g == 1kg")[0] is True
    assert expression.parse_string("1h == 3600s")[0] is True


def test_compound_expressions():
    expr = "x: (value > 10kg) and (value < 20kg)"
    rule_obj = rule.parse_string(expr)[0]
    validate = rules_to_functions([rule_obj])["x"]

    assert validate(value=Number(15, SiUnit(None, "kg"))) is True
    assert validate(value=Number(5, SiUnit(None, "kg"))) is False
    assert validate(value=Number(25, SiUnit(None, "kg"))) is False
