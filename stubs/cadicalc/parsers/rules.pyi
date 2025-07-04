from .parser_definitions import Boolean as Boolean, Expression as Expression, Identifier as Identifier, Number as Number, Prefixed as Prefixed, Rule as Rule, SiUnit as SiUnit, TimeUnit as TimeUnit, UnaryExpression as UnaryExpression, Unit as Unit, rules_to_functions as rules_to_functions
from _typeshed import Incomplete
from pyparsing import ParseResults
from typing import Any

identifier: Incomplete

def resolve_identifier(results: ParseResults) -> Identifier:
    """Resolve the identifier from the parsed results.

    Args:
        results (ParseResults): The parsed results containing the identifier.

    Returns:
        Identifier: An instance of Identifier with the resolved value.
    """

digits: Incomplete
si_prefix: Incomplete
si_unit: Incomplete

def resolve_si_unit(results: ParseResults) -> SiUnit:
    """Resolve the SI unit from the parsed results.

    Args:
        results (ParseResults): The parsed results containing prefix and unit.

    Returns:
        SiUnit: An instance of SiUnit with the resolved prefix and unit.
    """

time_unit: Incomplete

def resolve_time_unit(results: ParseResults) -> TimeUnit:
    """Resolve the time unit from the parsed results.

    Args:
        results (ParseResults): The parsed results containing prefix and unit.

    Returns:
        TimeUnit: An instance of TimeUnit with the resolved prefix and unit.
    """

unit: Incomplete

def resolve_unit(results: ParseResults) -> Unit:
    """Resolve the unit from the parsed results.

    Args:
        results (ParseResults): The parsed results containing the unit.

    Returns:
        Unit: An instance of Unit with the resolved value.
    """

number: Incomplete

def resolve_number(results: ParseResults) -> Number:
    """Resolve the number from the parsed results.

    Args:
        results (ParseResults): The parsed results containing the number and unit.

    Returns:
        Number: An instance of Number with the resolved value and unit.
    """

boolean: Incomplete
operand = number | boolean | identifier
binary_operators: Incomplete
binary_boolean_operators: Incomplete
prefix_unary_operators: Incomplete
prefix_unary_with_space: Incomplete
operator: Incomplete
boolean_operator: Incomplete
expression: Incomplete
atom = number | boolean | identifier
parenthesized: Incomplete
term: Incomplete

def resolve_unary_expr(results: ParseResults) -> UnaryExpression: ...

comment: Incomplete

def resolve_expression(results: ParseResults | list[Any]) -> Expression | UnaryExpression: ...

rule: Incomplete
LS: Incomplete
LE: Incomplete
empty_line: Incomplete
rules: Incomplete

def resolve_rule(results: ParseResults): ...
def parse_rules(rule_string: str): ...
def parse_as_raw(rule_string: str): ...
def parse_rules_string(rule_string: str) -> list[Rule]: ...
