import logging
from dataclasses import dataclass
from typing import Any, Optional

from ..parsers import PackedRuleFunction
from ..parsers.parser_definitions import create_number_or_boolean
from ..parsers.rules import Rule, parse_rules_string, rules_to_functions

ScoreParameters = tuple[str, type]


def sort_functions_by_dependencies(functions: list[PackedRuleFunction]) -> list[PackedRuleFunction]:
    """Sort functions by their dependencies using a topological sort algorithm.

    Args:
        functions: List of PackedRuleFunction objects to sort

    Returns:
        Sorted list of PackedRuleFunction objects where dependencies come before dependents
    """
    # Create a mapping of function identifiers to functions for easy lookup
    function_map = {func.identifier: func for func in functions}

    # Build a dependency graph: function_id -> list of function_ids it depends on
    graph = {}
    for func in functions:
        # Find which other functions this function depends on
        deps = [param for param in func.parameters if param in function_map]
        graph[func.identifier] = deps

    # Perform topological sort
    result = []
    visited = set()
    temp_visited = set()

    def visit(node):
        if node in temp_visited:
            # Circular dependency detected
            logging.warning(f"Circular dependency detected involving {node}")
            return

        if node not in visited:
            temp_visited.add(node)

            # Visit all dependencies first
            for dep in graph.get(node, []):
                visit(dep)

            temp_visited.remove(node)
            visited.add(node)
            result.append(function_map[node])

    # Visit all nodes
    for func_id in graph:
        if func_id not in visited:
            visit(func_id)

    # If not all functions were added due to circular dependencies,
    # add the remaining ones
    included_ids = {func.identifier for func in result}
    for func in functions:
        if func.identifier not in included_ids:
            result.append(func)

    return result


def apply_rules(
    rules: dict[str, PackedRuleFunction],
    parameters: dict[str, Any],
) -> dict[str, Any]:
    """Apply the rules with given parameters and return the state."""
    state = {}
    for rule in rules.values():
        for param in rule.parameters:
            state.update({param: None})
    state.update(parameters)

    # Sort rules by their dependencies
    validation_rules = sort_functions_by_dependencies(list(rules.values()))

    # Apply rules in sorted order
    for rule in validation_rules:
        if not all(param in state for param in rule.parameters):
            raise ValueError(f"Missing parameters for rule {rule.identifier}: {rule.parameters}")

    for rule in validation_rules:
        _params = {param: state[param] for param in rule.parameters}
        # filter out parameters that are not defined in the rule function
        _params = {k: v for k, v in _params.items() if v is not None}
        logging.debug("Applying rule %s with parameters: %s", rule.identifier, _params)
        # check if all parameters are present
        if not all(param in _params for param in rule.parameters):
            raise ValueError(f"Missing parameters for rule {rule.identifier}: {rule.parameters}")
        _s = rule(**_params)
        state.update({rule.identifier: _s})

    return state


@dataclass
class Score:
    """Base class and blanket implementation for all scores."""

    description: Optional[str]
    _required_parameters: list[ScoreParameters]
    # original text
    _text: str
    # parsed rules
    _rules: list[Rule]

    _functions: dict[str, PackedRuleFunction] | None = None

    def __post_init__(self) -> None:
        """Post-initialization checks."""
        logging.debug("Initializing Score with text:\n%s", self._text)
        self._check()
        self._init_functions()
        logging.debug("Score initialized with parameters: %s", self._required_parameters)

    def _check(self) -> None:
        """Check if the score parsed correctly."""
        logging.debug("Checking score parsing for text:\n%s", self._text)
        if not self._rules:
            raise ValueError("No rules parsed from the text.")
        if not self._required_parameters:
            raise ValueError("No parameters parsed from the text.")
        for rule in self._rules:
            if not isinstance(rule, Rule):
                raise TypeError(f"Expected Rule, got {type(rule)} for rule {rule.identifier}")

    def _init_functions(self) -> None:
        """Initialize the functions from the rules."""
        logging.debug("Initializing functions from rules.")
        self._functions = {
            ident: PackedRuleFunction(
                identifier=ident, function=func_dict["function"], parameters=func_dict["parameters"]
            )
            for ident, func_dict in rules_to_functions(self._rules).items()
        }

    @property
    def functions(self) -> dict[str, PackedRuleFunction]:
        """Get the functions of the score."""
        return self._functions or {}

    @property
    def required_parameters(self) -> list[ScoreParameters]:
        """Get the required parameters for the score."""
        return self._required_parameters or []

    def evaluate(self, context: dict[str, Any]) -> dict:
        """Evaluate the score with the given context."""
        # convert context values to Parser-compatible types
        for key, value in context.items():
            assert isinstance(value, (int, float)), (
                f"Expected int or float for {key}, got {type(value)}"
            )
            try:
                context[key] = create_number_or_boolean(value)
            except ValueError:
                logging.warning("Could not convert %s to float, keeping as is.", value)

        logging.debug("Evaluating score with context: %s", context)
        if not self._functions:
            raise ValueError("No functions available for evaluation.")
        return apply_rules(self._functions, context)


def score_from_text(
    text: str,
    description: Optional[str] = None,
) -> Score:
    """Create a Score object from the given text."""
    try:
        rules = parse_rules_string(text)
    except Exception as e:
        raise ValueError(f"Invalid rule syntax: {e}") from e

    # generate functions from rules
    if not rules:
        raise ValueError("No rules found in the provided text.")

    return Score(
        description=description,
        _required_parameters=[(rule.ident.ident, float) for rule in rules],
        _text=text,
        _rules=rules,
    )
