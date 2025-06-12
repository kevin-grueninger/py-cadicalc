from typing import Any

from cadicalc.parsers.parser_definitions import (
    Boolean,
    Expression,
    Identifier,
    Number,
    Prefixed,
    Rule,
    SiUnit,
    TimeUnit,
    UnaryExpression,
    Unit,
    evaluate_expression,
)
from cadicalc.parsers.rules import (
    digits,
    expression,
    identifier,
    number,
    resolve_expression,
    # resolve_unary_operator,
    # number_with_unit,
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
    assert si_unit.parse_string("g")[0] == SiUnit(None, "g")
    assert si_unit.parse_string("kL")[0] == SiUnit("k", "L")
    assert time_unit.parse_string("min")[0] == TimeUnit("min")
    assert time_unit.parse_string("ns")[0] == TimeUnit(Prefixed("n", "s"))
    assert unit.parse_string("mm")[0] == Unit(SiUnit("m", "m"))
    assert unit.parse_string("kL")[0] == Unit(SiUnit("k", "L"))
    assert unit.parse_string("ns")[0] == Unit(TimeUnit(Prefixed("n", "s")))
    assert unit.parse_string("g")[0] == Unit(SiUnit(None, "g"))
    assert unit.parse_string("min")[0] == Unit(TimeUnit("min"))


def test_number_parsing():
    assert isinstance(number.parse_string(instring="123")[0], Number)
    assert isinstance(number.parse_string("123g")[0], Number)
    assert isinstance(number.parse_string("123 g")[0], Number)
    assert isinstance(number.parse_string("123            g")[0], Number)
    assert isinstance(number.parse_string("123g ")[0], Number)
    assert isinstance(number.parse_string("123kg")[0], Number)
    assert isinstance(number.parse_string("123  kg")[0], Number)
    assert isinstance(number.parse_string("123s")[0], Number)
    assert isinstance(number.parse_string("123min")[0], Number)
    assert isinstance(number.parse_string("123min")[0], Number)
    assert isinstance(number.parse_string("123ns")[0], Number)
    assert isinstance(number.parse_string("123m")[0], Number)


def test_expression_parsing():
    def _check_expression(expr, a, op, b):
        assert isinstance(expr, Expression)
        assert expr.a == a
        assert expr.op == op
        assert expr.b == b

    _check_expression(
        expression.parse_string("123")[0], Number(number=123.0, unit=None), None, None
    )

    _check_expression(
        expression.parse_string("123g")[0],
        Number(number=123.0, unit=Unit(SiUnit(None, "g"))),
        None,
        None,
    )

    _check_expression(
        expression.parse_string("123m")[0],
        Number(number=123.0, unit=Unit(SiUnit(None, "m"))),
        None,
        None,
    )

    _check_expression(
        expression.parse_string("123 + 456")[0],
        Number(number=123.0, unit=None),
        "+",
        Number(number=456.0, unit=None),
    )

    _check_expression(
        expression.parse_string("123 < 456")[0],
        Number(number=123.0, unit=None),
        "<",
        Number(number=456.0, unit=None),
    )

    _check_expression(
        expression.parse_string("(123) + (456)")[0],
        Expression(Number(number=123.0, unit=None), None, None),
        "+",
        Expression(Number(number=456.0, unit=None), None, None),
    )
    _check_expression(
        expression.parse_string("(1 + 2) + (3 + 4)")[0],
        Expression(a=Number(number=1.0, unit=None), op="+", b=Number(number=2.0, unit=None)),
        "+",
        Expression(a=Number(number=3.0, unit=None), op="+", b=Number(number=4.0, unit=None)),
    )

    _check_expression(
        expression.parse_string("123 < 456kg")[0],
        Number(number=123.0, unit=None),
        "<",
        Number(number=456.0, unit=Unit(SiUnit("k", "g"))),
    )


def test_expression_evaluation():
    def eval_expr(expr_str) -> Any | Number | Boolean | Expression:
        return evaluate_expression(expression.parse_string(expr_str)[0])  # type: ignore

    # Test numeric operations
    assert eval_expr("123 + 456") == Number(number=579.0, unit=None)
    assert eval_expr("123 < 456") == Boolean(val=True)
    assert eval_expr("(123) + (456)") == Number(number=579.0, unit=None)

    # # Test unit operations
    assert eval_expr("123g < 456g") == Boolean(val=True)
    assert eval_expr("123m + 456m") == Number(number=579.0, unit=Unit(SiUnit(None, "m")))

    # Test mixed time units
    assert eval_expr("123s + 456h") == Number(number=1641723.0, unit=Unit(TimeUnit("s")))

    # Test mixed units (should not evaluate)
    result = expression.parse_string("123 < 456g")[0]
    assert isinstance(result, Expression)
    assert result.op == "<"


def test_rule_parsing():
    assert isinstance(rule.parse_string("abc: 123 < 456")[0], Rule)
    assert isinstance(rule.parse_string("abc: 123 < 456 + 789")[0], Rule)
    assert isinstance(rule.parse_string("abc: 123 < (456 + 789)")[0], Rule)
    assert isinstance(rule.parse_string("abc: (123 < 456) + 789")[0], Rule)


def test_dot_delimited_identifiers():
    result = rule.parse_string("abc.def: 123 < 456")[0]
    assert isinstance(result, Rule)
    assert result.ident.ident == "abc.def"
    assert str(result.expr) == "123.0 < 456.0"


def test_multiple_rules():
    result = rules.parse_string("abc: 123 < 456 * 789\r\nxyz: 123 < 456 * 789").as_list()
    assert len(result) == 2
    assert all(isinstance(r, Rule) for r in result)


def test_validation_rules() -> None:
    test_string = """weight: 0 < x < 100
    height: 0 < x < 100
    bmi: 10 < x < 200"""
    parsed_rules = rules.search_string(test_string).as_list()[0]
    functions = rules_to_functions(parsed_rules)

    assert functions["weight"]["function"](x=Number(50, None)) == Boolean(True)
    assert functions["height"]["function"](x=Number(150, None)) == Boolean(False)
    assert functions["bmi"]["function"](x=Number(150, None)) == Boolean(True)


def test_unit_conversion():
    def eval_expr(expr_str) -> Any | Number | Boolean | Expression:
        return evaluate_expression(expression.parse_string(expr_str)[0])  # type: ignore

    assert eval_expr("1kg > 500g") == Boolean(val=True)
    assert eval_expr("1000g == 1kg") == Boolean(val=True)
    assert eval_expr("1h == 3600s") == Boolean(val=True)


def test_compound_expressions():
    expr = "x: (value > 10kg) and (value < 20kg)"
    rule_obj = rule.search_string(expr).as_list()[0]
    validate = rules_to_functions(rule_obj)["x"]

    assert validate["function"](value=Number(15, Unit(SiUnit("k", "g")))) == Boolean(val=True)
    assert validate["function"](value=Number(5, Unit(SiUnit("k", "g")))) == Boolean(val=False)
    assert validate["function"](value=Number(25, Unit(SiUnit("k", "g")))) == Boolean(val=False)


def test_unit_preservation():
    from cadicalc.parsers.parser_definitions import _handle_number_operands

    a = Number(number=123.0, unit=Unit(SiUnit(None, "m")))
    b = Number(number=456.0, unit=Unit(SiUnit(None, "m")))
    result = _handle_number_operands("+", a, b)
    assert result == Number(number=579.0, unit=Unit(SiUnit(None, "m")))


def test_unary_operator_parsing():
    # Test unary operators with numbers
    def _check_unary_expression(val, expected_op, expected_type, expected_value):
        val = val.a  # resolve_expression will return an Expression
        assert isinstance(val, UnaryExpression)
        operand = val.operand
        op = val.op
        assert op == expected_op
        assert isinstance(operand, expected_type)
        if isinstance(operand, Number):
            assert operand.number == expected_value
        elif isinstance(operand, Boolean):
            assert operand.val == expected_value

    # Note that the number parser usually handles signed integers correctly,
    val = resolve_expression(["-", Number(number=5, unit=None)])
    _check_unary_expression(val, "-", Number, 5.0)

    val = resolve_expression(["+", Number(number=5, unit=None)])
    _check_unary_expression(val, "+", Number, 5.0)

    val = resolve_expression(["!", Boolean(val=True)])
    _check_unary_expression(val, "!", Boolean, True)

    val = resolve_expression(["~", Boolean(val=True)])
    _check_unary_expression(val, "~", Boolean, True)


def test_mixed_unary_expression():
    # Test unary expressions with units
    expr = "-5kg + 10kg"
    val = expression.parse_string(expr).as_list()[0]
    assert isinstance(val.a, UnaryExpression)
    assert val.a.op == "-"
    assert isinstance(val.a.operand, Number)
    assert isinstance(val.b, Number)
    assert val.b.number == 10.0

    test_string = "x: -5kg + 10kg"
    val = rule.parse_string(test_string).as_list()[0]
    assert isinstance(val, Rule)
    assert val.ident == Identifier("x")

    assert isinstance(val.expr, Expression)
    val = val.expr
    assert isinstance(val.a, UnaryExpression)
    assert val.a.op == "-"
    assert isinstance(val.a.operand, Number)
