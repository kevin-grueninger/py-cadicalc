"""Module for the validation rules for the patient parameters."""

from ast import Expression, parse
from enum import Enum
from typing import Any, Callable, NewType, Tuple

from numpy import stack
from parsec import (
    ParseError,
    Parser,
    between,
    choice,
    digit,
    generate,
    letter,
    many,
    many1,
    regex,
    space,
    spaces,
    string,
    try_choice,
    try_choices,
    try_choices_longest,
)
import parsec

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


class Rule:
    def __init__(self, variable: Identifier, expression: Any) -> None:
        self.variable = variable
        self.expression = expression

    def __repr__(self) -> str:
        return f"Rule({self.variable}, {self.expression})"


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
def parse_operator():
    """Parses an operator."""
    operator = yield spaces() >> regex(r"==|<=|>=|!=|<|>|[+\-*/]")
    return Operator("".join(operator).strip())


@generate  # type: ignore
def parse_unary_operator():
    """Parses an unary operator."""
    operator = yield spaces() >> try_choices(
        string("+"),
        string("-"),
    )
    return Operator("".join(operator).strip())


@generate  # type: ignore
def parse_unary_expression():
    """Parses an unary expression."""
    operator = yield spaces() >> parse_unary_operator
    expression = yield spaces() >> parse_expression
    return MathExpression(Number(0), Operator(operator), expression)


@generate  # type: ignore
def parse_minimal_binary():
    """Parses a binary expression."""
    left = yield spaces() >> (parse_number | parse_identifier)
    operator: Operator = yield spaces() >> parse_operator
    right = yield spaces() >> (parse_number | parse_identifier)
    return MathExpression(left, operator, right)


@generate  # type: ignore
def parse_minimal_trinary():
    """Parses a trinary expression."""
    left = yield spaces() >> (parse_number | parse_identifier)
    operator1: Operator = yield spaces() >> parse_operator
    middle = yield spaces() >> (parse_number | parse_identifier)
    operator2: Operator = yield spaces() >> parse_operator
    right = yield spaces() >> (parse_number | parse_identifier)
    return MathExpression(MathExpression(left, operator1, middle), operator2, right)


@generate  # type: ignore
def parse_binary_expression():
    """Parses a binary expression."""

    parser = parse_number | parse_identifier

    left = yield spaces() >> parser
    operator = yield spaces() >> parse_operator
    right = yield spaces() >> parser << spaces()
    return MathExpression(left, operator, right)


@generate  # type: ignore
def parse_parentheses_expression():
    """Parses a parentheses expression."""
    parsed_expressions = []
    pex = try_choices(
        parse_identifier.desc("identifier"),
        parse_number.desc("number"),
        parse_number_with_unit.desc("number with unit"),
        parse_minimal_binary.desc("minimal binary expression"),
        parse_binary_expression.desc("binary expression"),
        parse_minimal_trinary.desc("minimal trinary expression"),
    ).desc("parantheses expression")
    while True:
        try:
            expression = yield spaces() >> between(
                string("("), string(")"), spaces() >> pex << spaces()
            )
            parsed_expressions.append(expression)
        except ParseError as err:
            print(err)
            break
    return parsed_expressions


@generate  # type: ignore
def parse_expression():
    """Parses an expression."""
    stack = []
    lp = spaces() >> string("(")
    rp = spaces() >> string(")")
    p_in = spaces() >> (
        (parse_identifier | parse_number)
        | between(
            lp, rp, spaces() >> (parse_identifier | parse_number).desc("expression in parentheses")
        )
    ).desc("expression")
    p_op = spaces() >> parse_operator.desc("operator")

    def in_parentheses(parser):
        return between(spaces() >> lp, spaces() >> rp, spaces() >> parser)

    # first operand
    # operator, operand, operator, operand, ...
    # last operand
    first = yield spaces() >> (p_in | in_parentheses(p_in))
    stack.append(first)

    while True:
        try:
            op = yield try_choices(spaces() >> p_op)
            operand = yield try_choices(spaces() >> (p_in | in_parentheses(p_in)))
            stack.append(op)
            stack.append(operand)
        except:
            break

    x = stack[0]
    i = 1
    while i < len(stack):
        x = MathExpression(x, stack[i], stack[i + 1])
        i += 2

    return x


@generate  # type: ignore
def parse_rule():
    """A rule defines a variable and an expression to validate it.
    <variable>: <expression>
    """

    # Parse the variable name
    identifier = yield spaces() >> parse_identifier.desc("variable")
    # Skip the colon
    yield spaces() >> string(":")
    # Parse the expression
    expression = yield spaces() >> parse_expression.desc("main expression") << spaces()

    return Rule(identifier, expression)


@generate  # type: ignore
def parse_rules():
    """Parses a list of rules."""
    rules = yield spaces() >> many(spaces() >> parse_rule << spaces()) << spaces()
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
    print(parse_binary_expression.parse_strict("123 + 456"))
    print(parse_binary_expression.parse_strict("123 < 456"))
    # print(parse_parentheses_expression.parse_strict("(123 < 456)"))
    print(parse_expression.parse("123 + 456"))
    print(parse_expression.parse_strict("(123) + (456)"))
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

    test_string = """
    weight: 0 < x < 100
    height: 0 < x < 100
    bmi: 10 < x < 200"""
    print(parse_rules.parse_strict(test_string))
