from dataclasses import dataclass
from typing import Callable, Generic, Literal, Optional, TypeVar

import pyparsing as pp
from pyparsing import ParseResults

# pp.enable_all_warnings()

_si_prefixes = ["n", "µ", "u", "m", "d", "a", "h", "k", "M", "G", "T", "E", "Y"]
SiPrefix = Literal["n", "µ", "u", "m", "d", "a", "h", "k", "M", "G", "T", "E", "Y"]
_si_units = ["g", "L", "m"]
SiUnitLiteral = Literal["g", "L", "m"]  # expand if needed
_time_literal = ["s", "min", "h", "d", "a"]
TimeLiteral = Literal["s", "min", "h", "d", "a"]
_operators = ("+", "-", "*", "/", "^", "<", ">", "<=", ">=", "==", "and", "&", "or", "|")
Operator = Literal["+", "-", "*", "/", "^", "<", ">", "<=", ">=", "==", "and", "&", "or", "|"]
_binary_operators = ("+", "-", "*", "/", "^")
_prefix_unary_operators = ("-", "+", "!")
_prefix_unary_operators_with_space = "not"

identifier = pp.Combine(
    pp.common.identifier() + pp.ZeroOrMore(pp.Char(".") + pp.common.identifier())
)("identifier")


@identifier.set_parse_action
def resolve_identifier(results: ParseResults):
    return Identifier(results.identifier)  # type: ignore


digits = pp.common.number().set_parse_action(lambda s: float(s[0]))  # type: ignore
si_prefix = pp.one_of(" ".join(_si_prefixes)).set_name("si_prefix")

si_unit = (
    pp.Opt(si_prefix).set_results_name("prefix") + pp.one_of(_si_units).set_results_name("unit")
).set_results_name("si_unit")


def resolve_si_unit(results: ParseResults) -> "SiUnit":
    prefix = results.get("prefix")
    unit = results.get("unit")
    if prefix is not None:
        assert prefix in _si_prefixes
    assert unit in _si_units
    return SiUnit(prefix=prefix, unit=unit)  # type: ignore # type checks with Literals are iffy


si_unit.set_parse_action(resolve_si_unit)

time_unit = (
    (
        si_prefix.set_results_name("prefix") + pp.Literal("s").set_results_name("unit")
    ).set_results_name("si_time")
    | pp.one_of(_time_literal).set_results_name("unit")
).set_results_name("time_unit")


def resolve_time_unit(results: ParseResults):
    time: ParseResults = results
    if time.get("prefix"):
        unit = Prefixed(prefix=time.prefix, value=time.unit)  # type: ignore
    else:
        unit = time.unit
    return TimeUnit(unit)  # type: ignore


time_unit.set_parse_action(resolve_time_unit)

# unit = si_unit | time_unit
unit = pp.Group(
    pp.Optional(pp.one_of("n µ u m d a h k M G T E Y")).set_results_name("prefix")
    + pp.one_of("g L m s min h d a").set_results_name("unit")
) | pp.Group(pp.one_of("g L m s min h d a").set_results_name("unit"))


def resolve_unit(results: ParseResults):
    unit_literal = results[0].unit  # type: ignore
    if unit_literal in _si_units:
        return Unit(resolve_si_unit(results[0]))  # type: ignore
    elif unit_literal in _time_literal:
        return Unit(resolve_time_unit(results[0]))  # type: ignore
    raise ValueError("Unknown unit")


unit.leave_whitespace().set_parse_action(resolve_unit)("unit")

# Combine the number with its unit, ensuring the unit is parsed correctly
number = digits.set_results_name("number") + pp.Opt(unit).set_results_name("unit")
number.set_name("number")


@number.set_parse_action
def resolve_number(results: ParseResults) -> "Number":
    value: float = results.number  # type: ignore
    unit: Unit | None = results.unit if "unit" in results else None  # type: ignore
    return Number(number=value, unit=unit)


def _parse_bool(s: str) -> bool:
    if s.lower() == "true":
        return True
    if s.lower() == "false":
        return False
    raise ValueError(f"Invalid boolean value: {s}")


boolean = pp.one_of("True true False false").set_parse_action(lambda s: Boolean(_parse_bool(s[0])))(  # type: ignore
    "boolean"
)

operand = number | boolean | identifier
operand.set_name("operand")

binary_operators = pp.one_of("+ - * / ^ <= < >= > == and & or |").set_results_name("operator")(
    "operator"
)
prefix_unary_operators = pp.one_of("- + !").set_results_name("operator")("unary operator")
prefix_unary_with_space = (
    pp.one_of("not").set_results_name("operator")("prefix operator word").leave_whitespace()
)
operator = pp.one_of("+ - * / ^ < > <= >= == and & or |").set_results_name("operator")

expression = pp.Forward()

# Base elements for expressions
atom = number | boolean | identifier

# Handle parenthesized expressions - this will preserve the parentheses structure
parenthesized = pp.Group(pp.Suppress("(") + expression + pp.Suppress(")")).set_parse_action(
    lambda toks: toks[0]
)

# Define the term as either an atom or a parenthesized expression
term = atom | parenthesized

# Define the expression using infix_notation
expression <<= pp.infix_notation(
    term,
    [
        (prefix_unary_operators, 1, pp.opAssoc.RIGHT),
        (prefix_unary_with_space, 1, pp.opAssoc.RIGHT),
        (binary_operators, 2, pp.opAssoc.LEFT),
    ],
)("expression")


# Define a comment parser
comment = pp.Suppress(pp.Literal("#") + pp.rest_of_line)


# Parser structure diagram:
#
# unit
# ├── si_unit
# │   ├── prefix (optional)
# │   └── unit
# └── time_unit
#     ├── prefix (optional)
#     └── unit
#
# number
# ├── digits
# └── unit (optional)
#
# expression
# ├── operand
# │   ├── number
# │   └── identifier
# └── operators
#     ├── "-"
#     ├── "+"
#     ├── "^"
#     ├── "*"
#     ├── "/"
#     ├── "<"
#     ├── ">"
#     ├── "<="
#     ├── ">="
#     ├── "=="
#     ├── "and"
#     └── "or"
#
# rule
# ├── identifier
# └── expression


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

    def __repr__(self):
        return f"Identifier(ident: {self.ident})"

    def human_readable(self, translator: Callable[[str], str]) -> str:
        return translator(self.ident)


@dataclass
class SiUnit:
    prefix: Optional[SiPrefix]
    unit: SiUnitLiteral

    def __str__(self):
        if self.prefix is None:
            return self.unit
        return f"{self.prefix} {self.unit}"

    def __repr__(self):
        return f"SiUnit(prefix: {self.prefix}, unit:{self.unit})"


T = TypeVar("T")


@dataclass
class Prefixed(Generic[T]):
    prefix: SiPrefix
    value: T

    def __str__(self):
        return f"{self.prefix}{T!s}"

    def __repr__(self):
        return f"Prefixed({self.prefix!r}{self.value!r})"


@dataclass
class TimeUnit:
    unit: TimeLiteral | Prefixed[Literal["s"]]

    def __str__(self):
        return str(self.unit)

    def __repr__(self):
        return f"TimeUnit({self.unit})"


@dataclass
class Unit:
    unit: SiUnit | TimeUnit

    def __str__(self):
        return str(self.unit)

    def __repr__(self):
        return f"Unit({self.unit})"


@dataclass
class Number:
    number: int | float
    unit: Optional[Unit]

    def value(self) -> int | float:
        return self.number

    def __str__(self) -> str:
        return str(self.number) + (f" {self.unit}" if self.unit else "")

    def __repr__(self):
        return f"Number(number: {self.number}, unit: {self.unit})"


@dataclass
class Expression:
    a: "Expression | Number | Boolean | Identifier"
    op: Optional[Operator] = None
    b: Optional["Expression | Number | Boolean | Identifier"] = None

    def __str__(self):
        if self.op is None:
            return str(self.a)
        return f"{self.a} {self.op} {self.b}"

    def __repr__(self):
        if self.op is None:
            return f"Expression(a: {self.a!r})"
        return f"Expression(a: {self.a!r}, op: {self.op}, b: {self.b!r})"

    def human_readable(self, translator: Callable[[str], str] = id) -> str:  # type: ignore
        """We need to only translate identifiers."""
        if isinstance(self.a, (Identifier, Expression)):
            a = self.a.human_readable(translator)
        else:
            a = str(self.a)
        if isinstance(self.b, (Identifier, Expression)):
            b = self.b.human_readable(translator)
        else:
            b = str(self.b)
        if self.op is None:
            return a
        return f"{a} {self.op!s} {b}"


@dataclass
class Rule:
    ident: Identifier
    expr: Expression

    def __str__(self):
        return f"{self.ident!s}: {self.expr!s}"

    def __repr__(self):
        return f"Rule(ident: {self.ident!r}, expr: {self.expr!r})"


@dataclass
class Boolean:
    val: bool

    def value(self) -> bool:
        return self.val

    def __str__(self):
        return str(self.val)

    def __repr__(self):
        return f"Boolean(value: {self.val})"


def create_number_or_boolean(value, unit=None) -> Number | Boolean:
    if isinstance(value, bool):
        return Boolean(val=value)
    return Number(number=value, unit=unit)


def resolve_expression(results: ParseResults) -> Expression:
    if isinstance(results, (Number, Boolean, Identifier)):
        return Expression(results, None, None)
    if isinstance(results, Expression):
        return results
    if len(results) == 1:
        return resolve_expression(results[0])  # type: ignore

    num_token = len(results)
    if num_token >= 3:
        _comp_ops = ("<", ">", "<=", ">=", "==")

        # Handle chained comparisons like "0 < x < 100"
        if num_token > 3 and results[1] in _comp_ops:
            # Start with first comparison
            chain = Expression(results[0], results[1], results[2])  # type: ignore
            remaining = results[3:]
            previous_value = results[2]

            while len(remaining) >= 2:
                if remaining[0] in _comp_ops:
                    # Create comparison between previous value and next value
                    curr_comp = Expression(previous_value, remaining[0], remaining[1])  # type: ignore
                    # Link with previous comparisons using AND
                    chain = Expression(chain, "and", curr_comp)
                    previous_value = remaining[1]
                    remaining = remaining[2:]
                else:
                    break

            if remaining:
                return resolve_expression([chain, *remaining])  # type: ignore
            return chain

        # Handle non-chained expressions
        x = Expression(results[0], results[1], results[2])  # type: ignore
        return resolve_expression([x, *results[3:]])  # type: ignore
    return results[0]  # type: ignore


expression.set_parse_action(resolve_expression)

rule = pp.Group(
    identifier.set_results_name("identifier")
    + pp.Char(":")("colon").suppress()
    + expression.set_results_name("expression")
    # + pp.Optional(pp.LineEnd() | pp.StringEnd()).suppress()
).set_name("rule")

LS, LE = map(pp.Suppress, (pp.lineStart, pp.lineEnd))
LS.set_name("LineStart")
LE.set_name("LineEnd")

empty_line = pp.LineStart() + pp.ZeroOrMore(pp.White()) + pp.LineEnd()

rules = (
    (
        pp.ZeroOrMore(
            rule,
        )
    )
    .set_name("rules")
    .ignore(empty_line)
    .ignore(comment)
)


@rule.set_parse_action
def resolve_rule(results: ParseResults):
    ident = results[0].identifier  # type: ignore
    expr = results[0].expression  # type: ignore
    return Rule(ident=ident, expr=expr)  # type: ignore


rules.set_parse_action(lambda results: results.asList())


def map_op(op: str, a: float | bool, b: float | bool) -> float | bool:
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
        case "==":
            return a == b
        case "and" | "&":
            return a and b
        case "or" | "|":
            return a or b
    raise ValueError(f"Unknown operator: {op}")


def _unpack_value(value: Number | Boolean) -> float | bool:
    if isinstance(value, Number):
        return value.number
    if isinstance(value, Boolean):
        return value.val
    return value


def _number_is_time_unit(number: Number) -> bool:
    return number.unit is not None and isinstance(number.unit.unit, TimeUnit)


def _time_to_seconds(value: float, literal: TimeLiteral) -> float:
    conversion_factors = {
        "s": 1,
        "min": 60,
        "h": 3600,
        "d": 86400,
        "a": 31536000,
    }
    return value * conversion_factors[literal]


def _time_to_unit(value: float, _from: TimeLiteral, to: TimeLiteral) -> float:
    conversion_factors = {
        "s": 1,
        "min": 60,
        "h": 3600,
        "d": 86400,
        "a": 31536000,
    }
    return value * conversion_factors[_from] / conversion_factors[to]


def evaluate_expression(
    expr: Expression | Number | Boolean | Identifier, **kwargs
) -> Number | Boolean | Identifier | Expression:
    if isinstance(expr, (Number, Boolean)):
        return expr

    if isinstance(expr, Identifier):
        # Try to resolve the identifier from kwargs
        if expr.ident in kwargs:
            return kwargs[expr.ident]
        return expr

    if expr.op is None:
        assert expr.b is None
        return evaluate_expression(expr.a, **kwargs)

    assert expr.b is not None

    # Evaluate left and right operands
    a = expr.a
    b = expr.b
    op = expr.op

    # If either operand is an Expression, evaluate it fully
    if isinstance(a, Expression):
        a = evaluate_expression(a, **kwargs)
    if isinstance(b, Expression):
        b = evaluate_expression(b, **kwargs)

    # resolve identifiers
    if isinstance(a, Identifier):
        a = evaluate_expression(a, **kwargs)
    if isinstance(b, Identifier) and b.ident in kwargs:
        b = evaluate_expression(b, **kwargs)

    # Handle operations between numbers
    if isinstance(a, Number) and isinstance(b, Number):
        return _handle_number_operands(op, a, b)

    # Handle boolean operations
    if isinstance(a, Boolean) and isinstance(b, Boolean):
        return Boolean(map_op(op, a.val, b.val))  # type: ignore

    # Mixed types - return unevaluated expression
    return Expression(a, op, b)


def get_required_parameters(expr: Expression):
    params = set()

    def _collect_identifiers(e):
        if isinstance(e, Identifier):
            params.add(e.ident)
        elif isinstance(e, Expression):
            _collect_identifiers(e.a)
            if e.b is not None:
                _collect_identifiers(e.b)

    _collect_identifiers(expr)
    return params


def rule_to_function(rule: Rule):
    def validate(**kwargs):
        return evaluate_expression(rule.expr, **kwargs)

    required_params = get_required_parameters(rule.expr)
    return {"function": validate, "parameters": list(required_params)}


def rules_to_functions(
    rules: list[Rule],
) -> dict[str, dict[str, Callable[..., float | bool]]]:
    return {rule.ident.ident: rule_to_function(rule) for rule in rules}


def parse_rules(rule_string: str):
    parsed_rules = rules.parse_string(rule_string)
    functions = rules_to_functions(parsed_rules)  # type: ignore
    return functions


def parse_as_raw(rule_string: str):
    return rules.parse_string(rule_string).as_list()


def parse_rules_string(rule_string: str) -> list[Rule]:
    return rules.parse_string(rule_string).as_list()


# Add this function to handle number operands which is referenced in tests
def _handle_number_operands(op: str, a: Number, b: Number) -> Number | Boolean:
    """Handle operations between two Number operands."""
    # Check units compatibility
    if a.unit and b.unit:
        # For time units, convert to same base
        if _number_is_time_unit(a) and _number_is_time_unit(b):
            a_val = a.number
            b_val = _time_to_unit(b.number, b.unit.unit.unit, a.unit.unit.unit)  # type: ignore
            result_val = map_op(op, a_val, b_val)
            return create_number_or_boolean(result_val, a.unit)
        # For other units, convert to base units
        else:
            a_val = convert_to_base_unit(a.number, a.unit.unit)
            b_val = convert_to_base_unit(b.number, b.unit.unit)
            result_val = map_op(op, a_val, b_val)
            return create_number_or_boolean(result_val, a.unit)

    # For operations without units
    result_val = map_op(op, a.number, b.number)

    # Preserve unit for operations that should keep units (addition, subtraction)
    result_unit = a.unit if op in ("+", "-") and a.number != 0 else None
    return create_number_or_boolean(result_val, result_unit)


if __name__ == "__main__":
    from pprint import pprint

    # parsed_string = expression.parse_string("x < 100")
    # pprint(parsed_string)
    parsed_string = expression.parse_string("0 < 5 < 2 < 100")[0]
    pprint(parsed_string)
    expr = evaluate_expression(parsed_string)  # type: ignore
    pprint(expr)
