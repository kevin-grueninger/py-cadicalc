"""Module for the validation rules for the patient parameters."""

from ast import Expression
from enum import Enum
from typing import Any, Callable, NewType, Tuple

from parsec import (
    Parser,
    choice,
    digit,
    generate,
    letter,
    many1,
    space,
    spaces,
    string,
    try_choice,
    try_choices,
    try_choices_longest,
)

""" An expression can have following format:
<expression>: <identifier> # must match the identifier
<expression>: <math expression> # must match the mathematical expression
<expression>: <expression> <operator> <expression>
<expression>: (<expression>)


TODO: the must be an expression with the rule's identifier 
      this expression is assigned to on the left side
<math expression>: <number> <operator> <number>


<operator>: < | > | == | != | <= | >=
<number>: [-]?[0-9]+ | [-]?[0-9]+ <unit>
<identifier>: [a-zA-Z\\-\\_]+
<unit>: [<SI-prefix>]?<SI-Unit> | <time-unit>
"""


class Identifier:
    def __init__(self, name: str) -> None:
        self.name = name

    def __repr__(self) -> str:
        return f"Identifier({self.name})"


class Prefix:
    def __init__(self, prefix: str) -> None:
        self.prefix = prefix

    def __repr__(self) -> str:
        return f"Prefix({self.prefix})"


class Unit:
    def __init__(self, unit: str, prefix) -> None:
        self.unit = unit
        self.prefix = prefix

    def __repr__(self) -> str:
        return f"Unit({self.unit})"

    def __eq__(self, other: Any) -> bool:
        if isinstance(other, Unit):
            return self.unit == other.unit and self.prefix == other.prefix
        return False


class NumberWithUnit:
    def __init__(self, value: Any, unit: Unit) -> None:
        self.value = value
        self.unit = unit

    def __repr__(self) -> str:
        return f"NumberWithUnit({self.value}, {self.unit})"


class Number:
    def __init__(self, value: int) -> None:
        self.value = value

    def __repr__(self) -> str:
        return f"Number({self.value})"

    def __add__(self, other: "Number | int") -> "Number":
        if isinstance(other, Number):
            return Number(self.value + other.value)
        return Number(self.value + other)

    def __mul__(self, other: "Number | int") -> "Number":
        if isinstance(other, Number):
            return Number(self.value * other.value)
        return Number(self.value * other)

    def __sub__(self, other: "Number | int") -> "Number":
        if isinstance(other, Number):
            return Number(self.value - other.value)
        return Number(self.value - other)

    def __truediv__(self, other: "Number | int") -> "Number":
        if isinstance(other, Number):
            return Number(self.value // other.value)
        return Number(self.value // other)

    def __lt__(self, other: Any) -> bool:
        if isinstance(other, Number):
            return self.value < other.value
        return False

    def __gt__(self, other: Any) -> bool:
        if isinstance(other, Number):
            return self.value > other.value
        return False

    def __le__(self, other: Any) -> bool:
        if isinstance(other, Number):
            return self.value <= other.value
        return False

    def __ge__(self, other: Any) -> bool:
        if isinstance(other, Number):
            return self.value >= other.value
        return False

    def __eq__(self, other: Any) -> bool:
        if isinstance(other, Number):
            return self.value == other.value
        return False

    def __ne__(self, other: Any) -> bool:
        if isinstance(other, Number):
            return self.value != other.value
        return False


class Operator:
    def __init__(self, operator: str) -> None:
        self.symbol = operator
        match operator:
            case "<":
                self.operator = lambda a, b: a < b
            case ">":
                self.operator = lambda a, b: a > b
            case "==":
                self.operator = lambda a, b: a == b
            case "!=":
                self.operator = lambda a, b: a != b
            case "<=":
                self.operator = lambda a, b: a <= b
            case ">=":
                self.operator = lambda a, b: a >= b
            case "+":
                self.operator = lambda a, b: a + b
            case "-":
                self.operator = lambda a, b: a - b
            case "*":
                self.operator = lambda a, b: a * b
            case "/":
                self.operator = lambda a, b: a / b
            case _:
                raise ValueError(f"Invalid operator: {operator}")

    def __call__(self, a: Any, b: Any) -> Any:
        return self.operator(a, b)

    def __repr__(self) -> str:
        return f"Operator(`{self.symbol}`)"


class MathExpression:
    def __init__(self, left: Any, operator: Operator, right: Any) -> None:
        self.left = left
        self.operator = operator
        self.right = right

    def __repr__(self) -> str:
        return f"MathExpression({self.left}, {self.operator}, {self.right})"


def reduce(expr: Any) -> Any:
    if isinstance(expr, MathExpression):
        left = reduce(expr.left)
        right = reduce(expr.right)
        if isinstance(left, Number) and isinstance(right, Number):
            return Number(expr.operator(left.value, right.value))
        elif isinstance(left, NumberWithUnit) and isinstance(right, NumberWithUnit):
            if left.unit != right.unit:
                raise ValueError(f"Unit mismatch: {left.unit} != {right.unit}")
            return NumberWithUnit(expr.operator(left.value, right.value), left.unit)
    return expr


@generate  # type: ignore
def parse_identifier():
    """Parses an identifier."""
    identifier = yield spaces() >> many1(letter())
    yield spaces()
    return Identifier("".join(identifier).strip())


@generate  # type: ignore
def parse_digits():
    """Parses a number."""
    number = yield spaces() >> many1(digit())
    return int("".join(number).strip())


@generate  # type: ignore
def parse_si_unit():
    """Parses a unit."""

    """
    So far valid units are
    - any SI prefix (e.g. k, M, G, m, u, n, p)
    - the SI units g, L
    """
    si_prefix = yield spaces() >> try_choices(
        string("k"),
        string("M"),
        string("G"),
        string("m"),
        string("u"),
        string("n"),
        string("p"),
        string(""),
    )
    si_unit = yield spaces() >> try_choices(string("g"), string("L"))

    return Unit("".join(si_prefix).strip(), Prefix("".join(si_unit).strip()))


@generate  # type: ignore
def parse_time_unit():
    """Parses a time unit."""
    time_unit = yield spaces() >> try_choices(
        string("s"), string("min"), string("h"), string("d"), string("w"), string("y")
    )
    return Unit("".join(time_unit).strip(), None)


@generate  # type: ignore
def parse_unit():
    """Parses a unit."""
    unit = yield spaces() >> try_choices(parse_si_unit, parse_time_unit)
    return unit


@generate  # type: ignore
def parse_number_with_unit():
    """Parses a number with a unit."""
    number = yield spaces() >> parse_digits
    unit = yield spaces() >> parse_unit
    return NumberWithUnit(number, unit)


@generate  # type: ignore
def parse_number():
    """Parses a number."""
    number = yield spaces() >> try_choices_longest(parse_digits, parse_number_with_unit)
    return number


@generate  # type: ignore
def parse_math_expression():
    """Parses a mathematical expression."""
    left = yield spaces() >> parse_number.desc("left number")
    operator = yield spaces() >> try_choices(
        string("+"), string("-"), string(s="*"), string("/")
    ).desc("operator")
    right = yield spaces() >> parse_number.desc("right number")
    return MathExpression(left, Operator(operator), right)


@generate  # type: ignore
def parse_comparison_expression():
    """Parses a comparison expression."""
    left = yield spaces() >> try_choices(
        parse_parentheses_expression, parse_math_expression, parse_number, parse_identifier
    )
    operator = yield spaces() >> try_choices(
        string("<"), string(">"), string("=="), string("!="), string("<="), string(">=")
    )
    right = yield spaces() >> try_choices(
        parse_parentheses_expression, parse_math_expression, parse_number, parse_identifier
    )

    return (left, Operator(operator), right)


@generate  # type: ignore
def parse_parentheses_expression():
    """Parses a parentheses expression."""
    yield spaces() >> string("(") << spaces()
    expression = yield parse_expression
    yield spaces() >> string(")") << spaces()
    return expression


@generate  # type: ignore
def parse_expression():
    """Parses an expression."""
    expression = (
        yield spaces()
        >> try_choices_longest(
            parse_parentheses_expression.desc("parentheses"),
            parse_comparison_expression.desc("comparison"),
            parse_math_expression.desc("math"),
            parse_number.desc("number"),
            parse_identifier.desc("identifier"),
        )
        << spaces()
    )
    return expression


@generate  # type: ignore
def parse_rule():
    """A rule defines a variable and an expression to validate it.
    <variable>: <expression>
    """

    # Parse the variable name
    variable = yield spaces() >> parse_identifier.desc("variable")
    # Skip the colon
    yield spaces() >> string(":")
    # Parse the expression
    expression = yield spaces() >> parse_expression.desc("main expression") << spaces()

    return (variable, expression)


@generate  # type: ignore
def parse_rules():
    """Parses a list of rules."""
    rules = yield spaces() >> many1(parse_rule) << spaces()
    return rules


# quick test
if __name__ == "__main__":
    print(parse_identifier.parse_strict("abc"))
    print(parse_digits.parse_strict("123"))
    print(parse_si_unit.parse_strict("kL"))
    print(parse_time_unit.parse_strict("min"))
    print(parse_unit.parse_strict("kL"))
    print(parse_number_with_unit.parse_strict("123kL"))
    print(parse_number_with_unit.parse_strict("123g"))
    print(parse_number.parse_strict("123"))
    print(parse_number.parse_strict("123g"))
    print(parse_math_expression.parse_strict("123 + 456"))
    print(parse_comparison_expression.parse_strict("123 < 456"))
    print(parse_parentheses_expression.parse_strict("(123 < 456)"))
    print(parse_expression.parse_strict("123 < 456"))
    print(parse_expression.parse_strict("123 < 456g"))
    print(parse_expression.parse_strict("123 < 456 + 789"))
    print(parse_expression.parse_strict("123 < (456 + 789)"))
    print(parse_rule.parse_strict("abc: 123 < 456"))
    print(parse_rule.parse_strict("abc: 123 < 456 + 789"))
    print(parse_rule.parse_strict("abc: 123 < (456 + 789)"))
    # print(parse_rule.parse_strict("abc: (123 < 456) + 789"))
    print(parse_rules.parse_strict("abc: 123 < 456 * 789\nxyz: 123 < 456 * 789"))

    # test reduce
    print(reduce(MathExpression(Number(1), Operator("+"), Number(2))))
    print(reduce(MathExpression(Number(1), Operator("+"), NumberWithUnit(2, Unit("g", None)))))

    expr1 = MathExpression(
        NumberWithUnit(1, Unit("g", None)), Operator("+"), NumberWithUnit(1, Unit("g", None))
    )
    print(reduce(expr1))
