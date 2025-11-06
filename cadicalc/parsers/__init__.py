"""Module for text parsers and utilities."""

from . import parser_definitions
from . import rules_pyparsing as rules

RuleFunction = parser_definitions.RuleFunction
PackedRuleFunction = parser_definitions.PackedRuleFunction
FunctionCall = parser_definitions.FunctionCall

Number = parser_definitions.Number
Boolean = parser_definitions.Boolean
Identifier = parser_definitions.Identifier
Expression = parser_definitions.Expression
UnaryExpression = parser_definitions.UnaryExpression


def collect_identifiers(
    e: Expression | Number | Boolean | Identifier | FunctionCall | UnaryExpression,
    params: set[str] | None = None,
) -> set[str]:
    """Recursively collect identifiers from an expression."""
    if params is None:
        params = set()
    if isinstance(e, Identifier):
        params.add(e.ident)
    elif isinstance(e, Expression):
        collect_identifiers(e.a, params)
        if e.b is not None:
            collect_identifiers(e.b, params)
    elif isinstance(e, FunctionCall):
        # Collect parameters from function arguments
        for arg in e.args:
            collect_identifiers(arg, params)
    elif isinstance(e, UnaryExpression):
        collect_identifiers(e.operand, params)
    return params


def get_required_parameters(expr: Expression) -> set[str]:
    """Extract all parameter identifiers from an expression."""
    return collect_identifiers(expr, set())


parse_rules = rules.parse_rules
parse_rules_string = rules.parse_rules_string

__all__ = [
    "Boolean",
    "Expression",
    "FunctionCall",
    "Identifier",
    "Number",
    "PackedRuleFunction",
    "RuleFunction",
    "UnaryExpression",
    "collect_identifiers",
    "get_required_parameters",
    "parse_rules",
    "parse_rules_string",
    "rules",
    "rules",
]
