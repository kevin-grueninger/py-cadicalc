"""Parser definitions for parsing rules from text."""

from typing import Any

import pyparsing as pp
from pyparsing import ParseResults

from .parser_definitions import (
    Boolean,
    Expression,
    FunctionCall,
    Identifier,
    Number,
    Prefixed,
    Rule,
    SiUnit,
    TimeUnit,
    UnaryExpression,
    Unit,
    _prefix_unary_operators,
    _si_prefixes,
    _si_units,
    _time_literal,
    rules_to_functions,
)

pp.ParserElement.enablePackrat()

# pp.enable_all_warnings()


identifier = pp.Combine(
    pp.common.identifier() + pp.ZeroOrMore(pp.Char(".") + pp.common.identifier())
)("identifier")


@identifier.set_parse_action
def resolve_identifier(results: ParseResults) -> Identifier:
    """Resolve the identifier from the parsed results.

    Args:
        results (ParseResults): The parsed results containing the identifier.

    Returns:
        Identifier: An instance of Identifier with the resolved value.
    """
    return Identifier(results.identifier)  # type: ignore


digits = pp.common.number().set_parse_action(lambda s: float(s[0]))  # type: ignore
si_prefix = pp.one_of(" ".join(_si_prefixes)).set_name("si_prefix")

si_unit = (
    pp.Opt(si_prefix).set_results_name("prefix") + pp.one_of(_si_units).set_results_name("unit")
).set_results_name("si_unit")


def resolve_si_unit(results: ParseResults) -> "SiUnit":
    """Resolve the SI unit from the parsed results.

    Args:
        results (ParseResults): The parsed results containing prefix and unit.

    Returns:
        SiUnit: An instance of SiUnit with the resolved prefix and unit.
    """
    if not isinstance(results, ParseResults):
        raise ValueError("Expected ParseResults, got {}".format(type(results)))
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


def resolve_time_unit(results: ParseResults) -> TimeUnit:
    """Resolve the time unit from the parsed results.

    Args:
        results (ParseResults): The parsed results containing prefix and unit.

    Returns:
        TimeUnit: An instance of TimeUnit with the resolved prefix and unit.
    """
    if not isinstance(results, ParseResults):
        raise ValueError("Expected ParseResults, got {}".format(type(results)))
    # If the prefix is present, it will be in the 'prefix' key
    # Otherwise, it will be None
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


def resolve_unit(results: ParseResults) -> Unit:
    """Resolve the unit from the parsed results.

    Args:
        results (ParseResults): The parsed results containing the unit.

    Returns:
        Unit: An instance of Unit with the resolved value.
    """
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
    """Resolve the number from the parsed results.

    Args:
        results (ParseResults): The parsed results containing the number and unit.

    Returns:
        Number: An instance of Number with the resolved value and unit.
    """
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

# Forward declaration for expression (needed for function arguments)
expression = pp.Forward()

# Function call parser: function_name(arg1, arg2, ...)
# We need a separate identifier parser for function names to avoid conflicts
func_name_identifier = pp.Combine(
    pp.common.identifier() + pp.ZeroOrMore(pp.Char(".") + pp.common.identifier())
)("func_identifier")


@func_name_identifier.set_parse_action
def resolve_func_name_identifier(results: ParseResults) -> Identifier:
    """Resolve the function name identifier from the parsed results."""
    # The actual text is in results[0]
    return Identifier(str(results[0]))


function_call = pp.Group(
    func_name_identifier.set_results_name("function_name")
    + pp.Suppress("(")
    + pp.Optional(
        pp.delimited_list(expression, delim=",")
    ).set_results_name("arguments")
    + pp.Suppress(")")
).set_name("function_call")


@function_call.set_parse_action
def resolve_function_call(results: ParseResults) -> FunctionCall:
    """Resolve a function call from the parsed results.
    
    Args:
        results: The parsed results containing function name and arguments.
        
    Returns:
        FunctionCall: An instance of FunctionCall with the function name and evaluated arguments.
    """
    func_group = results[0]
    
    # Get the function name - it should be an Identifier object
    func_name_obj = func_group.function_name  # type: ignore
    
    if isinstance(func_name_obj, Identifier):
        func_name = func_name_obj.ident
    else:
        func_name = str(func_name_obj)
    
    # Get arguments list, or empty list if no arguments
    args = func_group.arguments.as_list() if "arguments" in func_group else []  # type: ignore
    
    return FunctionCall(name=func_name, args=args)


binary_operators = pp.one_of("+ - * / ^ %").set_results_name("operator")("operator")
# Separate comparison and logical operators for correct precedence
comparison_operators = pp.one_of("< > <= >= ==").set_results_name("operator")("comparison operator")
logical_operators = pp.one_of("and & or | xor").set_results_name("operator")("logical operator")

prefix_unary_operators = pp.one_of(" ".join(_prefix_unary_operators)).set_results_name("operator")(
    "unary operator"
)
prefix_unary_with_space = (
    pp.one_of("not").set_results_name("operator")("prefix operator word").leave_whitespace()
)
operator = pp.one_of("+ - * / ^").set_results_name("operator")("arithmetic operator")
boolean_operator = pp.one_of(" < > <= >= == and & or | ~").set_results_name("operator")(
    "boolean operator"
)

# Base elements for expressions - function_call must come before identifier
# to match function_name() before matching function_name as an identifier
atom = number | boolean | function_call | identifier

# Handle parenthesized expressions - this will preserve the parentheses structure
parenthesized = pp.Group(pp.Suppress("(") + expression + pp.Suppress(")")).set_parse_action(
    lambda toks: toks[0]
)

# Define the term as either an atom or a parenthesized expression
term = (atom | parenthesized)("term")


def resolve_unary_expr(results: ParseResults) -> UnaryExpression:
    if len(results) != 1:
        raise ValueError(f"Expected exactly 1 result, got {len(results)}")

    unary = results[0]
    if not isinstance(unary, ParseResults):
        raise ValueError(f"Expected ParseResults, got {type(unary)}")

    if "unary operator" not in unary:
        raise ValueError("Missing 'unary operator' in parse results")

    if "term" not in unary:
        raise ValueError("Missing 'term' in parse results")

    op = unary["unary operator"]
    term = unary["term"]

    # Validate operator
    if not isinstance(op, str) or op not in _prefix_unary_operators:
        raise ValueError(f"Invalid unary operator: {op}")

    operand = resolve_expression(term)

    # Only unwrap expressions that are clearly wrapper expressions
    if (
        isinstance(operand, Expression)
        and operand.op is None
        and operand.b is None
        and operand.a is not None
    ):
        operand = operand.a

    # Validate final operand type
    if not isinstance(operand, (Number, Boolean, Identifier, Expression)):
        raise ValueError(f"Invalid operand type: {type(operand)}")

    return UnaryExpression(op=op, operand=operand)  # type: ignore


# Define the expression using infix_notation with proper operator precedence
expression <<= pp.infix_notation(
    term,
    [
        (
            (prefix_unary_operators | prefix_unary_with_space),
            1,
            pp.opAssoc.RIGHT,
            resolve_unary_expr,
        ),
        (binary_operators, 2, pp.opAssoc.LEFT),  # Arithmetic operators (highest precedence)
        (comparison_operators, 2, pp.opAssoc.LEFT),  # Comparison operators (medium precedence)
        (logical_operators, 2, pp.opAssoc.LEFT),  # Logical operators (lowest precedence)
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
#     └── "not"
#
# rule
# ├── identifier
# └── expression


def resolve_expression(results: ParseResults | list[Any]) -> Expression | UnaryExpression | FunctionCall:
    if isinstance(results, (Number, Boolean, Identifier, FunctionCall)):
        return Expression(a=results, op=None, b=None)
    if isinstance(results, (Expression, UnaryExpression)):
        return results

    # Handle ParseResults from infix_notation
    if isinstance(results, ParseResults):
        # infix_notation typically returns nested structures
        # Convert to list for easier processing
        results_list = results.as_list()
        if len(results_list) == 1:
            return resolve_expression(results_list[0])
        # Process the flattened list
        return resolve_expression(results_list)

    num_token = len(results)
    if num_token == 1:
        return resolve_expression(results[0])  # type: ignore

    if num_token == 2 and results[0] in _prefix_unary_operators:
        op = results[0]
        operand = results[1]
        assert isinstance(operand, (Number, Boolean, Identifier, Expression))
        assert op in _prefix_unary_operators and isinstance(op, str)
        return Expression(
            UnaryExpression(
                op=op,  # type: ignore
                operand=operand,  # type: ignore
            )
        )

    if num_token >= 3:
        _comp_ops = ("<", ">", "<=", ">=", "==")
        _logical_ops = ("and", "&", "or", "|")
        _arith_ops = ("+", "-", "*", "/", "^")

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

        # Handle normal binary expressions: operand operator operand
        if num_token == 3:
            left = (
                resolve_expression(results[0])
                if not isinstance(results[0], (Number, Boolean, Identifier))
                else results[0]
            )
            op = results[1]
            right = (
                resolve_expression(results[2])
                if not isinstance(results[2], (Number, Boolean, Identifier))
                else results[2]
            )
            return Expression(left, op, right)  # type: ignore

        # Handle longer expressions recursively
        if num_token > 3:
            # Build expression tree left-associatively
            x = Expression(
                resolve_expression(results[0])
                if not isinstance(results[0], (Number, Boolean, Identifier))
                else results[0],
                results[1],
                resolve_expression(results[2])
                if not isinstance(results[2], (Number, Boolean, Identifier))
                else results[2],
            )  # type: ignore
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


def parse_rules(rule_string: str):
    parsed_rules = rules.parse_string(rule_string)
    functions = rules_to_functions(parsed_rules)  # type: ignore
    return functions


def parse_as_raw(rule_string: str):
    return rules.parse_string(rule_string).as_list()


def parse_rules_string(rule_string: str) -> list[Rule]:
    # Parse rules strictly, ensuring all rules are valid
    return rules.parse_string(rule_string, parse_all=True).as_list()
