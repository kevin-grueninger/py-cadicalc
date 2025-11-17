"""Score calculation and metadata extraction module.

This module provides:
- Score: Base class for all medical scores with metadata extraction
- ScoreMetadata: Dataclass containing visualization metadata
- Enums for score types, units, and performance directions
"""

import logging
from dataclasses import dataclass
from enum import Enum
from typing import Any, Optional

from ..parsers import PackedRuleFunction
from ..parsers.parser_definitions import create_number_or_boolean
from ..parsers.rules import Rule, parse_rules_string, rules_to_functions

ScoreParameters = tuple[str, type]


class ScoreType(Enum):
    """Type of score for visualization purposes."""

    DISCRETE = "discrete"  # Integer values (0, 1, 2, 3...)
    CONTINUOUS = "continuous"  # Float values with decimal precision
    PERCENTAGE = "percentage"  # 0-100% values
    PROBABILITY = "probability"  # 0-1 probability values


class ScoreUnit(Enum):
    """Unit of measurement for scores."""

    POINTS = "points"
    PERCENTAGE = "percentage"
    YEARS = "years"
    RISK_RATIO = "risk_ratio"
    PROBABILITY = "probability"
    NONE = "none"


class PerformanceDirection(Enum):
    """Direction indicating better/worse performance."""

    HIGHER_IS_BETTER = "higher_better"  # Higher scores = better outcomes
    LOWER_IS_BETTER = "lower_better"  # Lower scores = better outcomes
    NEUTRAL = "neutral"  # No inherent good/bad direction


@dataclass
class ScoreMetadata:
    """Metadata for score visualization and interpretation."""

    name: str
    description: Optional[str] = None
    score_type: ScoreType = ScoreType.DISCRETE
    unit: ScoreUnit = ScoreUnit.POINTS
    min_value: float = 0.0
    max_value: float = 10.0
    performance_direction: PerformanceDirection = PerformanceDirection.NEUTRAL
    risk_categories: Optional[dict[str, tuple[float, float]]] = None
    
    # Output formatting fields
    primary_output: Optional[str] = None  # Main variable to display (e.g., "total_score")
    output_label: Optional[str] = None    # Human-readable label (e.g., "CHA₂DS₂-VASc Score")
    output_unit: Optional[str] = None     # Display unit (e.g., "points", "%")
    output_format: str = "{value}"        # Python format string (e.g., "{value:.2f}%")
    grade_variables: Optional[list[str]] = None  # Risk category variables (e.g., ["low_risk", "high_risk"])

    def __post_init__(self) -> None:
        """Initialize default risk categories if not provided."""
        if self.risk_categories is None:
            self.risk_categories = {}
        if self.grade_variables is None:
            self.grade_variables = []


def extract_metadata_from_text(text: str) -> ScoreMetadata:
    """Extract metadata from score text file header comments."""
    lines = text.split("\n")
    metadata = ScoreMetadata(name="Unknown Score")

    for line in lines:
        line = line.strip()
        if not line.startswith("#"):
            continue

        # Extract name from first comment line or explicit name field
        if "SCORE_NAME:" in line:
            metadata.name = line.split("SCORE_NAME:")[1].strip()
        elif "RANGE:" in line:
            range_str = line.split("RANGE:")[1].strip()
            if "-" in range_str:
                min_str, max_str = range_str.split("-")
                try:
                    metadata.min_value = float(min_str.strip())
                    metadata.max_value = float(max_str.strip())
                except ValueError:
                    pass
        elif "TYPE:" in line:
            type_str = line.split("TYPE:")[1].strip().lower()
            try:
                metadata.score_type = ScoreType(type_str)
            except ValueError:
                pass
        elif "PERFORMANCE:" in line:
            perf_str = line.split("PERFORMANCE:")[1].strip().lower()
            try:
                metadata.performance_direction = PerformanceDirection(perf_str)
            except ValueError:
                pass
        # Check for OUTPUT_UNIT before UNIT to avoid false match
        elif "OUTPUT_UNIT:" in line:
            metadata.output_unit = line.split("OUTPUT_UNIT:")[1].strip()
        elif "OUTPUT_FORMAT:" in line:
            metadata.output_format = line.split("OUTPUT_FORMAT:")[1].strip()
        elif "UNIT:" in line:
            unit_str = line.split("UNIT:")[1].strip().lower()
            try:
                metadata.unit = ScoreUnit(unit_str)
            except ValueError:
                pass
        elif "PRIMARY_OUTPUT:" in line:
            metadata.primary_output = line.split("PRIMARY_OUTPUT:")[1].strip()
        elif "OUTPUT_LABEL:" in line:
            metadata.output_label = line.split("OUTPUT_LABEL:")[1].strip()
        elif "GRADE_VARIABLES:" in line:
            # Parse comma-separated list of grade variables
            grade_str = line.split("GRADE_VARIABLES:")[1].strip()
            metadata.grade_variables = [v.strip() for v in grade_str.split(",")]

    return metadata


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
    _metadata: Optional[ScoreMetadata] = None
    
    def __init__(
        self,
        description: Optional[str] = None,
        _required_parameters: Optional[list[ScoreParameters]] = None,
        _text: str = "",
        _rules: Optional[list[Rule]] = None,
    ) -> None:
        """Initialize Score."""
        self.description = description
        self._required_parameters = _required_parameters or []
        self._text = _text
        self._rules = _rules or []
        self._functions = None
        self._metadata = None
        self.__post_init__()

    def __post_init__(self) -> None:
        """Post-initialization checks."""
        logging.debug("Initializing Score with text:\n%s", self._text)
        self._check()
        self._init_functions()
        self._extract_metadata()
        logging.debug("Score initialized with parameters: %s", self._required_parameters)

    def _extract_metadata(self) -> None:
        """Extract visualization metadata from the score text and rules."""
        # Extract basic metadata from text comments
        self._metadata = extract_metadata_from_text(self._text)

        # Enhance metadata by analyzing rules
        if self._functions:
            self._analyze_rules_for_metadata()

    def _analyze_rules_for_metadata(self) -> None:
        """Analyze rules to extract range and risk category information."""
        if not self._metadata or not self._functions:
            return

        # Look for score validation rules to determine range
        for rule_name, _rule in self._functions.items():
            if "_valid" in rule_name and "score" in rule_name:
                # This is a simplified extraction - in a real implementation,
                # you'd want to parse the rule text to extract actual bounds
                continue

        # Look for risk categorization rules
        risk_categories = {}
        for rule_name in self._functions.keys():
            risk_keywords = ["low_risk", "moderate_risk", "high_risk", "very_high_risk"]
            if any(risk in rule_name for risk in risk_keywords):
                # Extract category name
                category = rule_name.replace("_risk", "").replace("_", " ")
                # This is simplified - you'd want to parse the actual thresholds
                risk_categories[category] = (0.0, 100.0)

        if risk_categories and self._metadata:
            self._metadata.risk_categories = risk_categories

    @property
    def metadata(self) -> ScoreMetadata:
        """Get the score metadata for visualization."""
        if not self._metadata:
            return ScoreMetadata(name=self.description or "Unknown Score")
        return self._metadata

    def get_score_ranges(self) -> dict[str, tuple[float, float]]:
        """Extract score ranges from validation rules.

        Returns:
            Dictionary mapping score names to (min, max) tuples
        """
        ranges = {}
        if not self._functions:
            return ranges

        # Extract from metadata if available
        if self._metadata:
            ranges["total_score"] = (self._metadata.min_value, self._metadata.max_value)

        return ranges

    def get_risk_categories(self) -> dict[str, dict[str, Any]]:
        """Extract risk categorization thresholds.

        Returns:
            Dictionary with risk categories and their thresholds
        """
        categories = {}

        if self._metadata and self._metadata.risk_categories:
            for category, (min_val, max_val) in self._metadata.risk_categories.items():
                categories[category] = {
                    "min": min_val,
                    "max": max_val,
                    "description": category.replace("_", " ").title(),
                }

        return categories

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

    def get_input_parameters(self) -> list[str]:
        """Get the actual input parameters (unresolved variables) for the score.

        These are parameters that are referenced in rules but never defined (assigned)
        in the score rules. They must be provided by the user when evaluating the score.

        Returns:
            List of parameter names that need to be provided as inputs
        """
        if not self._functions:
            return []

        # Get all defined rule identifiers (left-hand side of rules)
        defined_identifiers = set(self._functions.keys())

        # Get all parameters referenced in rules (right-hand side)
        all_referenced_params = set()
        for func in self._functions.values():
            all_referenced_params.update(func.parameters)

        # Input parameters are those that are referenced but never defined
        input_params = all_referenced_params - defined_identifiers

        return sorted(input_params)

    def evaluate(self, context: dict[str, Any]) -> dict:
        """Evaluate the score with the given context.
        
        Returns a dictionary with the raw calculation results.
        Use format_output() to get a standardized output format for GUI display.
        """
        # convert context values to Parser-compatible types
        for key, value in context.items():
            assert isinstance(
                value, (int, float)
            ), f"Expected int or float for {key}, got {type(value)}"
            try:
                context[key] = create_number_or_boolean(value)
            except ValueError:
                logging.warning("Could not convert %s to float, keeping as is.", value)

        logging.debug("Evaluating score with context: %s", context)
        if not self._functions:
            raise ValueError("No functions available for evaluation.")

        result = apply_rules(self._functions, context)

        # Convert wrapped types to native Python types for user-friendly output
        return self._convert_to_native_types(result)
    
    def format_output(self, raw_results: dict[str, Any]) -> dict[str, Any]:
        """Format score results according to metadata for standardized GUI display.
        
        Args:
            raw_results: Raw calculation results from evaluate()
            
        Returns:
            Standardized output dictionary with:
            - value: Primary output value (float/int)
            - formatted: Formatted string representation
            - label: Human-readable label
            - unit: Unit of measurement
            - grade: Risk category information
            - results: Original raw results for advanced use
        """
        metadata = self.metadata
        
        # Determine primary output value
        if metadata.primary_output and metadata.primary_output in raw_results:
            primary_value = raw_results[metadata.primary_output]
        else:
            # Fallback: try common output names
            for key in ["total_score", "score", "risk_score", "final_risk"]:
                if key in raw_results:
                    primary_value = raw_results[key]
                    break
            else:
                # Last resort: use first numeric value
                primary_value = next((v for v in raw_results.values() 
                                     if isinstance(v, (int, float))), None)
        
        # Format the value using format string
        if primary_value is not None:
            try:
                formatted_value = metadata.output_format.format(value=primary_value)
            except (KeyError, ValueError):
                # Fallback to simple string conversion
                formatted_value = str(primary_value)
        else:
            formatted_value = "N/A"
        
        # Determine grade/risk category
        grade_info = self._determine_grade(raw_results, metadata.grade_variables)
        
        # Build standardized output
        return {
            "value": primary_value,
            "formatted": formatted_value,
            "label": metadata.output_label or metadata.name,
            "unit": metadata.output_unit or "",
            "grade": grade_info,
            "results": raw_results  # Keep all raw results for advanced use
        }
    
    def _determine_grade(
        self, 
        raw_results: dict[str, Any], 
        grade_variables: Optional[list[str]]
    ) -> dict[str, Any]:
        """Determine the risk grade/category from results.
        
        Args:
            raw_results: Raw calculation results
            grade_variables: List of grade variable names to check
            
        Returns:
            Dictionary with grade information
        """
        if not grade_variables:
            return {"name": "unknown", "label": "Unknown"}
        
        # Find which grade variable is true
        for grade_var in grade_variables:
            if grade_var in raw_results and raw_results[grade_var]:
                # Convert variable name to readable label
                label = grade_var.replace("_", " ").title()
                
                # Determine color based on risk level
                var_lower = grade_var.lower()
                if "low" in var_lower:
                    color = "#4caf50"  # Green
                elif "moderate" in var_lower or "intermediate" in var_lower:
                    color = "#ff9800"  # Orange
                elif "high" in var_lower or "very_high" in var_lower:
                    color = "#f44336"  # Red
                else:
                    color = "#2196f3"  # Blue (neutral)
                
                return {
                    "name": grade_var,
                    "label": label,
                    "color": color
                }
        
        # No grade variable is true, return neutral
        return {"name": "neutral", "label": "Neutral", "color": "#757575"}

    def _convert_to_native_types(self, obj: Any) -> Any:
        """Convert wrapped types to native Python types."""
        from ..parsers.parser_definitions import Boolean, Number

        if isinstance(obj, Number):
            return obj.number
        elif isinstance(obj, Boolean):
            return obj.val
        elif isinstance(obj, dict):
            return {k: self._convert_to_native_types(v) for k, v in obj.items()}
        elif isinstance(obj, list):
            return [self._convert_to_native_types(item) for item in obj]
        else:
            return obj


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
