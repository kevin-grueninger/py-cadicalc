from dataclasses import dataclass
from typing import Any, Generic, Literal, Optional, TypeVar, Iterable

import pyparsing as pp
from pyparsing import ParseResults

pp.enable_all_warnings()

_si_prefixes = ["n", "µ", "u", "m", "d", "a", "h", "k", "M", "G", "T", "E", "Y"]
_si_units = ["g", "L", "m"]
_time_literal = ["s", "min", "h", "d", "a"]
_operators = ["+", "-", "*", "/", "^", "<", ">", "<=", ">=", "and", "&", "or", "|"]
identifier = pp.common.identifier()
digits = pp.common.number()
si_prefix = pp.one_of(_si_prefixes)
# Update the unit parsing definitions
si_unit = pp.Opt(si_prefix) + pp.one_of(_si_units) + (pp.White() | pp.LineEnd() | pp.StringEnd())
time_unit = ((si_prefix + pp.Literal("s")) | pp.one_of(_time_literal)) + (pp.White() | pp.LineEnd() | pp.StringEnd())
unit = (si_unit | time_unit).leaveWhitespace()
# Update the number with unit parsing to handle the whitespace correctly
number_with_unit = pp.Combine(digits) + pp.Opt(unit.suppress().leaveWhitespace() + unit)
number = pp.Combine(digits) + pp.Opt(unit.suppress().leaveWhitespace() + unit)

expression = pp.Forward()
operand = (
    number_with_unit
    | number
    | identifier
    | pp.Group(pp.Suppress("(") + expression + pp.Suppress(")"))
)
expression <<= pp.infix_notation(
    operand,
    [
        ("-", 1, pp.OpAssoc.RIGHT),
        ("+", 1, pp.OpAssoc.RIGHT),
        ("^", 1, pp.OpAssoc.LEFT),
        (pp.one_of("* /"), 2, pp.OpAssoc.LEFT),
        (pp.one_of("+ -"), 2, pp.OpAssoc.LEFT),
        (pp.one_of("< >"), 2, pp.OpAssoc.LEFT),
        (pp.one_of("<= >="), 2, pp.OpAssoc.LEFT),
    ],
)
rule = identifier + pp.Char(":").suppress() + expression
rules = pp.OneOrMore(rule)


def convert_to_base_unit(value, unit):
    # Conversion factors for SI prefixes
    conversion_factors = {
        "n": 1e-9,
        "µ": 1e-6,
        "u": 1e-6,
        "m": 1e-3,
        "d": 1e-1,
        "a": 1e-18,
        "h": 1e2,
        "k": 1e3,
        "M": 1e6,
        "G": 1e9,
        "T": 1e12,
        "E": 1e18,
        "Y": 1e24,
    }
    if isinstance(unit, SiUnit) and unit.prefix:
        return value * conversion_factors[unit.prefix]
    if isinstance(unit, TimeUnit) and isinstance(unit.unit, Prefixed):
        return value * conversion_factors[unit.unit.prefix]
    return value


def convert_from_base_unit(value, unit):
    # Conversion factors for SI prefixes
    conversion_factors = {
        "n": 1e-9,
        "µ": 1e-6,
        "u": 1e-6,
        "m": 1e-3,
        "d": 1e-1,
        "a": 1e-18,
        "h": 1e2,
        "k": 1e3,
        "M": 1e6,
        "G": 1e9,
        "T": 1e12,
        "E": 1e18,
        "Y": 1e24,
    }
    if isinstance(unit, SiUnit) and unit.prefix:
        return value / conversion_factors[unit.prefix]
    if isinstance(unit, TimeUnit) and isinstance(unit.unit, Prefixed):
        return value / conversion_factors[unit.unit.prefix]
    return value


@dataclass
class Identifier:
    ident: str

    def __str__(self):
        return self.ident

    def __repr(self):
        return f"Identifier(ident: {self.ident})"


SiPrefix = Literal[tuple(_si_prefixes)]


@dataclass
class SiUnit:
    prefix: Optional[SiPrefix]
    unit: Literal[tuple(_si_units)]

    def __str__(self):
        if self.prefix is None:
            return self.unit
        return f"{self.prefix} {self.unit}"

    def __repr(self):
        return f"SiUnit(prefix: {self.prefix}, unit:{self.unit})"


T = TypeVar("T")


@dataclass
class Prefixed(Generic[T]):
    prefix: SiPrefix
    value: T

    def __str__(self):
        return f"{self.prefix}{T}"

    def __repr(self):
        return f"Prefixed({self.prefix!r}{self.value!r})"


@dataclass
class TimeUnit:
    unit: Literal[tuple(_time_literal)] | Prefixed[Literal["s"]]

    def __str__(self):
        return str(self.unit)

    def __repr(self):
        return f"TimeUnit({self.unit})"


@dataclass
class Unit:
    unit: SiUnit | TimeUnit


@dataclass
class Number:
    number: int | float
    unit: Optional[Unit]


@dataclass
class Expression:
    a: Any
    op: Optional[Literal[tuple(_operators)]] = None
    b: Optional[Any] = None

    def __str__(self):
        if self.op is None:
            return str(self.a)
        return f"{self.a} {self.op} {self.b}"

    def __repr(self):
        if self.op is None:
            return f"Expression(a: {self.a!r})"
        return f"Expression(a: {self.a!r}, op: {self.op}, b: {self.b!r})"


@dataclass
class Rule:
    ident: Identifier
    expr: Expression

    def __str__(self):
        f"{str(self.ident)}: {str(self.expr)}"

    def __repr(self):
        f"Rule(ident: {repr(self.ident)}, expr: {repr(self.expr)})"


@identifier.set_parse_action
def resolve_identifier(results: ParseResults):
    return Identifier(results[0])


@si_unit.set_parse_action
def resolve_si_unit(results: ParseResults):
    if len(results) < 2:
        return SiUnit(None, results[0])
    return SiUnit(results[0], results[1])


@number_with_unit.set_parse_action
def resolve_number_with_unit(results: ParseResults):
    value = float(results[0])
    unit = results[1] if len(results) > 1 else None
    if unit:
        if unit in _time_literal:
            return Number(number=value, unit=TimeUnit(unit=unit))
        return Number(number=value, unit=unit)
    return value


@number.set_parse_action
def resolve_number(results: ParseResults):
    value = float(results[0])
    unit = results[1] if len(results) > 1 else None
    if unit:
        if unit in _time_literal:
            return Number(number=value, unit=TimeUnit(unit=unit))
        return Number(number=value, unit=unit)
    return value


def _handle_number_operands(op: str, a: Number, b: Number) -> Number:
    if a.unit and b.unit:
        if isinstance(a.unit, SiUnit) and isinstance(b.unit, SiUnit) and a.unit.unit == b.unit.unit:
            a_value = convert_to_base_unit(a.number, a.unit)
            b_value = convert_to_base_unit(b.number, b.unit)
            result_value = map_op(op, a_value, b_value)
            return Number(number=convert_from_base_unit(result_value, a.unit), unit=a.unit)
        elif isinstance(a.unit, TimeUnit) and isinstance(b.unit, TimeUnit):
            a_value = convert_to_base_unit(a.number, a.unit)
            b_value = convert_to_base_unit(b.number, b.unit)
            result_value = map_op(op, a_value, b_value)
            return Number(number=convert_from_base_unit(result_value, a.unit), unit=a.unit)
    raise ValueError(f"Cannot apply operator {op} to {a} and {b}")


def map_op(op: str, a, b):
    if isinstance(a, Number) and isinstance(b, Number):
        return _handle_number_operands(op, a, b)
    match op:
        case "+":
            return a + b
        case "-":
            return a - b
        case "*":
            return a * b
        case "/":
            return a / b
        case "^":
            return a**b
        case "<":
            return a < b
        case ">":
            return a > b
        case "<=":
            return a <= b
        case ">=":
            return a >= b
        case "and" | "&":
            return a and b
        case "or" | "|":
            return a or b


def resolve_expression(results: ParseResults):
    def _handle_expression(a, op, b):
        if isinstance(a, ParseResults):
            a = resolve_expression(a)
        if isinstance(b, ParseResults):
            b = resolve_expression(b)
        if isinstance(a, (int, float)) and isinstance(b, (int, float)):
            return map_op(op, a, b)
        if isinstance(a, Number) and isinstance(b, Number):
            return map_op(op, a, b)
        return Expression(a=a, op=op, b=b)

    if len(results) == 1:
        if isinstance(results[0], ParseResults):
            return resolve_expression(results[0])
        return results[0]
    elif len(results) == 3:
        a, op, b = results
        return _handle_expression(a, op, b)
    elif len(results) == 5:
        a, op1, b, op2, c = results
        expr1 = _handle_expression(a, op1, b)
        # if both expressions are boolean, combine them
        if isinstance(expr1, bool):
            expr2 = _handle_expression(b, op2, c)
            return Expression(a=expr1, op="and", b=expr2)
        # else, evaluate the first expression and apply the second operator
        return _handle_expression(expr1, op2, c)
    else:
        raise ValueError(f"Unexpected number of elements in expression: {len(results)}")


expression.set_parse_action(resolve_expression)


@rule.set_parse_action
def resolve_rule(results: ParseResults):
    ident, expr = results
    return Rule(ident=ident, expr=expr)


def _print_parse(a):
    if isinstance(a, Iterable):
        print(" ".join(list(map(str, a))))
    else:
        print(str(a))


def evaluate_expression(expr: Expression, **kwargs):
    # Handle special case for ternary comparisons using "and"
    if expr.op == "and":
        return evaluate_expression(expr.a, **kwargs) and evaluate_expression(expr.b, **kwargs)

    # Get the value of left operand
    if isinstance(expr.a, Expression):
        a = evaluate_expression(expr.a, **kwargs)
    else:
        a = kwargs.get(expr.a.ident, expr.a) if isinstance(expr.a, Identifier) else expr.a

    # Get the value of right operand
    if isinstance(expr.b, Expression):
        b = evaluate_expression(expr.b, **kwargs)
    else:
        b = kwargs.get(expr.b.ident, expr.b) if isinstance(expr.b, Identifier) else expr.b

    # Handle Number objects without units
    if isinstance(a, Number) and a.unit is None:
        a = a.number
    if isinstance(b, Number) and b.unit is None:
        b = b.number

    return map_op(expr.op, a, b)


def rule_to_function(rule: Rule):
    def validate(**kwargs):
        return evaluate_expression(rule.expr, **kwargs)

    return validate


def rules_to_functions(rules: list[Rule]):
    return {rule.ident.ident: rule_to_function(rule) for rule in rules}


def test_rule_to_function_basic():
    # Simple numeric comparison rule
    rule = Rule(
        ident=Identifier("test"),
        expr=Expression(
            a=Expression(a=Number(10, None), op="<", b=Identifier("x")),
            op="and",
            b=Expression(a=Identifier("x"), op="<", b=Number(20, None))
        ),
    )

    validate = rule_to_function(rule)

    assert validate(x=15) == True
    assert validate(x=5) == False
    assert validate(x=25) == False


def test_rule_to_function_with_units():
    # Rule with SI units: 0 < x < 100
    rule = Rule(
        ident=Identifier("weight"),
        expr=Expression(
            a=Expression(a=Number(0, None), op="<", b=Identifier("x")),
            op="and",
            b=Expression(a=Identifier("x"), op="<", b=Number(100, None))
        ),
    )

    validate = rule_to_function(rule)

    assert validate(x=50) == True
    assert validate(x=0) == False
    assert validate(x=100) == False
    assert validate(x=-10) == False
    assert validate(x=150) == False


if __name__ == "__main__":
    print(identifier.parse_string("abc"))
    print(digits.parse_string("123"))
    print(si_prefix.parse_string("k"))
    print(si_unit.parse_string("kL"))
    print(time_unit.parse_string("min"))
    print(time_unit.parse_string("ns"))
    print(unit.parse_string("kL"))
    print(number_with_unit.parse_string("123kL"))
    print(number_with_unit.parse_string("123g"))
    print(number_with_unit.parse_string("123kg"))
    print(number.parse_string("123"))
    print(number.parse_string("123g"))
    print(number.parse_string("123kg"))
    print(expression.parse_string("123 + 456"))
    print(expression.parse_string("123 < 456"))
    print(expression.parse_string("(123 < 456)"))
    print(expression.parse_string("123 + 456"))
    print(expression.parse_string("(123) + (456)"))
    print(expression.parse_string("123 < 456"))
    print(expression.parse_string("123 < 456g"))
    print(expression.parse_string("123 < 456 + 789"))
    print(expression.parse_string("123 < (456 + 789)"))
    print(expression.parse_string("123g < 456g"))
    print(expression.parse_string("123m + 456m"))
    print(expression.parse_string("123s + 456h"))
    print(rule.parse_string("abc: 123 < 456"))
    print(rule.parse_string("abc: 123 < 456 + 789"))
    print(rule.parse_string("abc: 123 < (456 + 789)"))
    print(rule.parse_string("abc: (123 < 456) + 789"))
    print(rules.parse_string("abc: 123 < 456 * 789\nxyz: 123 < 456 * 789"))

    test_string = """ weight: 0 < x < 100\nheight: 0 < x < 100\nbmi: 10 < x < 200"""
    parsed_rules = rules.parse_string(test_string)
    print(parsed_rules)
    functions = rules_to_functions(parsed_rules)

    test_rule_to_function_basic()
    test_rule_to_function_with_units()

    print(functions["weight"](x=50))  # True
    print(functions["height"](x=150))  # False
    print(functions["bmi"](x=150))  # True
