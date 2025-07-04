from dataclasses import dataclass
from typing import Any

from ..parsers import PackedRuleFunction as PackedRuleFunction
from ..parsers.parser_definitions import create_number_or_boolean as create_number_or_boolean
from ..parsers.rules import (
    Rule as Rule,
)
from ..parsers.rules import (
    parse_rules_string as parse_rules_string,
)
from ..parsers.rules import (
    rules_to_functions as rules_to_functions,
)

ScoreParameters = tuple[str, type]

def sort_functions_by_dependencies(functions: list[PackedRuleFunction]) -> list[PackedRuleFunction]:
    """Sort functions by their dependencies using a topological sort algorithm.

    Args:
        functions: List of PackedRuleFunction objects to sort

    Returns:
        Sorted list of PackedRuleFunction objects where dependencies come before dependents
    """

def apply_rules(rules: dict[str, PackedRuleFunction], parameters: dict[str, Any]) -> dict[str, Any]:
    """Apply the rules with given parameters and return the state."""
@dataclass
class Score:
    """Base class and blanket implementation for all scores."""

    description: str | None
    def __post_init__(self) -> None:
        """Post-initialization checks."""
    @property
    def functions(self) -> dict[str, PackedRuleFunction]:
        """Get the functions of the score."""
    @property
    def required_parameters(self) -> list[ScoreParameters]:
        """Get the required parameters for the score."""
    def evaluate(self, context: dict[str, Any]) -> dict:
        """Evaluate the score with the given context."""

def score_from_text(text: str, description: str | None = None) -> Score:
    """Create a Score object from the given text."""
