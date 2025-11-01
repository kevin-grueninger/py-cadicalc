import logging
from dataclasses import dataclass
from typing import TYPE_CHECKING, Any, Callable, Generic, Optional, TypeVar

from pyparsing import ParseResults
from typing_extensions import Literal

if TYPE_CHECKING:
    from .function_registry import FunctionRegistry

# Constants for SI prefixes, units, time literals, and operators
_si_prefixes = ["n", "µ", "u", "m", "d", "a", "h", "k", "M", "G", "T", "E", "Y"]
SiPrefix = Literal["n", "µ", "u", "m", "d", "a", "h", "k", "M", "G", "T", "E", "Y"]
_si_units = ["g", "L", "m"]
SiUnitLiteral = Literal["g", "L", "m"]  # expand if needed
_time_literal = ["s", "min", "h", "d", "a"]
TimeLiteral = Literal["s", "min", "h", "d", "a"]
_operators = (
    "+",
    "-",
    "*",
    "/",
    "^",
    "%",
    "<",
    ">",
    "<=",
    ">=",
    "==",
    "and",
    "&",
    "or",
    "|",
    "not",
    "~",
)
Operator = Literal[
    "+", "-", "*", "/", "^", "%", "<", ">", "<=", ">=", "==", "and", "&", "or", "|", "not", "~"
]
_binary_operators = ("+", "-", "*", "/", "^", "%")
_prefix_unary_operators = ("-", "+", "!", "~", "not")
_prefix_unary_operators_with_space = "not"

# Type aliases

RuleFunction = Callable[..., float | bool]


@dataclass
class PackedRuleFunction:
    """Contains the rulefunction and required parameters."""

    identifier: str
    function: RuleFunction
    parameters: list[str]

    def __call__(self, *args: Any, **kwds: Any) -> Any:
        return self.function(*args, **kwds)


# Utility functions for conversions


def convert_to_base_unit(value: float | int, unit: "SiUnit | TimeUnit") -> float | int:
    """Convert a value to base unit from the specified unit."""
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


def convert_from_base_unit(value: float | int, unit: "SiUnit| TimeUnit") -> float | int:
    """Convert a value from base unit to the specified unit."""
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


# Data classes for various types used in the parser definitions


class HumanReadable:
    """Base class for human-readable objects."""

    def human_readable(self, translator: Callable[[str], str]) -> str:
        """Convert the object to a human-readable string using the provided translator."""
        raise NotImplementedError("Subclasses must implement this method.")


@dataclass
class Identifier(HumanReadable):
    ident: str

    def __str__(self):
        return self.ident

    def __repr__(self):
        return f"Identifier(ident: {self.ident})"

    def human_readable(self, translator: Callable[[str], str]) -> str:
        return translator(self.ident)


@dataclass
class SiUnit(HumanReadable):
    prefix: Optional[SiPrefix]
    unit: SiUnitLiteral

    def __str__(self):
        if self.prefix is None:
            return self.unit
        return f"{self.prefix} {self.unit}"

    def __repr__(self):
        return f"SiUnit(prefix: {self.prefix}, unit:{self.unit})"

    def human_readable(self, translator: Callable[[str], str]) -> str:
        if self.prefix is None:
            return translator(self.unit)
        return f"{translator(self.prefix)} {translator(self.unit)}"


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
class Number(HumanReadable):
    number: int | float
    unit: Optional[Unit] = None

    @property
    def value(self) -> int | float:
        return self.number

    def __str__(self) -> str:
        return str(self.number) + (f" {self.unit}" if self.unit else "")

    def __repr__(self):
        return f"Number(number: {self.number}, unit: {self.unit})"

    def human_readable(self, translator: Callable[[str], str]) -> str:
        """Convert the number to a human-readable string."""
        return str(self)

    # Arithmetic operators
    def __add__(self, other: "Number | Boolean") -> "Number":
        if isinstance(other, Number):
            return Number(self.number + other.number, self.unit)
        elif isinstance(other, Boolean):
            return Number(self.number + (1 if other.val else 0), self.unit)
        return NotImplemented

    def __sub__(self, other: "Number | Boolean") -> "Number":
        if isinstance(other, Number):
            return Number(self.number - other.number, self.unit)
        elif isinstance(other, Boolean):
            return Number(self.number - (1 if other.val else 0), self.unit)
        return NotImplemented

    def __mul__(self, other: "Number | Boolean") -> "Number":
        if isinstance(other, Number):
            return Number(self.number * other.number, self.unit)
        elif isinstance(other, Boolean):
            return Number(self.number * (1 if other.val else 0), self.unit)
        return NotImplemented

    def __truediv__(self, other: "Number | Boolean") -> "Number":
        if isinstance(other, Number):
            return Number(self.number / other.number, self.unit)
        elif isinstance(other, Boolean):
            divisor = 1 if other.val else 1  # Avoid division by zero
            return Number(self.number / divisor, self.unit)
        return NotImplemented

    def __pow__(self, other: "Number | Boolean") -> "Number":
        if isinstance(other, Number):
            return Number(self.number**other.number, self.unit)
        elif isinstance(other, Boolean):
            return Number(self.number ** (1 if other.val else 0), self.unit)
        return NotImplemented

    def __mod__(self, other: "Number | Boolean") -> "Number":
        if isinstance(other, Number):
            return Number(self.number % other.number, self.unit)
        elif isinstance(other, Boolean):
            divisor = 1 if other.val else 1  # Avoid division by zero
            return Number(self.number % divisor, self.unit)
        return NotImplemented

    # Comparison operators - return Boolean objects for type system consistency
    def __lt__(self, other: "Number | Boolean") -> "Boolean":
        if isinstance(other, Number):
            return Boolean(self.number < other.number)
        elif isinstance(other, Boolean):
            return Boolean(self.number < (1 if other.val else 0))
        return NotImplemented

    def __le__(self, other: "Number | Boolean") -> "Boolean":
        if isinstance(other, Number):
            return Boolean(self.number <= other.number)
        elif isinstance(other, Boolean):
            return Boolean(self.number <= (1 if other.val else 0))
        return NotImplemented

    def __gt__(self, other: "Number | Boolean") -> "Boolean":
        if isinstance(other, Number):
            return Boolean(self.number > other.number)
        elif isinstance(other, Boolean):
            return Boolean(self.number > (1 if other.val else 0))
        return NotImplemented

    def __ge__(self, other: "Number | Boolean") -> "Boolean":
        if isinstance(other, Number):
            return Boolean(self.number >= other.number)
        elif isinstance(other, Boolean):
            return Boolean(self.number >= (1 if other.val else 0))
        return NotImplemented

    def __eq__(self, other) -> "Boolean":
        if isinstance(other, Number):
            return Boolean(self.number == other.number)
        elif isinstance(other, Boolean):
            return Boolean(self.number == (1 if other.val else 0))
        return NotImplemented

    def __ne__(self, other) -> "Boolean":
        result = self.__eq__(other)
        if result is NotImplemented:
            return result
        return Boolean(not result.val)

    # Unary operators
    def __neg__(self) -> "Number":
        return Number(-self.number, self.unit)

    def __pos__(self) -> "Number":
        return Number(+self.number, self.unit)


@dataclass
class Function:
    name: str
    parameters: list[str]
    return_type: type


@dataclass
class FunctionCall(HumanReadable):
    """Represents a function call with a name and arguments."""

    name: str
    args: list["Expression | Number | Boolean | Identifier | FunctionCall"]

    def __str__(self):
        args_str = ", ".join(str(arg) for arg in self.args)
        return f"{self.name}({args_str})"

    def __repr__(self):
        return f"FunctionCall(name={self.name!r}, args={self.args!r})"

    def __format__(self, format_spec: str) -> str:
        """Format the function call for string interpolation."""
        return format(str(self), format_spec)

    def human_readable(self, translator: Callable[[str], str]) -> str:
        args_str = ", ".join(
            arg.human_readable(translator) if hasattr(arg, "human_readable") else str(arg)
            for arg in self.args
        )
        return f"{translator(self.name)}({args_str})"


@dataclass
class Expression(HumanReadable):
    a: "Expression | Number | Boolean | Identifier | FunctionCall"
    op: Optional[Operator] = None
    b: Optional["Expression | Number | Boolean | Identifier | FunctionCall"] = None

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
class UnaryExpression(HumanReadable):
    """Unary expression with an operator and a single operand."""

    op: Operator
    operand: "Expression | Number | Boolean | Identifier | FunctionCall"

    def __str__(self):
        return f"{self.op} {self.operand}"

    def __repr__(self):
        return f"UnaryExpression(op: {self.op!r}, operand: {self.operand!r})"

    def human_readable(self, translator: Callable[[str], str]) -> str:
        return f"{translator(self.op)} {self.operand.human_readable(translator)}"


@dataclass
class Rule:
    ident: Identifier
    expr: Expression

    def __str__(self):
        return f"{self.ident!s}: {self.expr!s}"

    def __repr__(self):
        return f"Rule(ident: {self.ident!r}, expr: {self.expr!r})"


@dataclass
class Boolean(HumanReadable):
    val: bool

    @property
    def value(self) -> bool:
        return self.val

    @property
    def number(self) -> float:
        """Return numeric representation for arithmetic compatibility."""
        return 1.0 if self.val else 0.0

    def __str__(self):
        return str(self.val)

    def __repr__(self):
        return f"Boolean(value: {self.val})"

    def human_readable(self, translator: Callable[[str], str]) -> str:
        """Convert the boolean to a human-readable string."""
        return translator(str(self.val).lower())

    # Arithmetic operators - Boolean acts as 0/1 in arithmetic
    def __add__(self, other: "Number | Boolean") -> "Number":
        from cadicalc.parsers.parser_definitions import Number

        self_val = 1 if self.val else 0
        if isinstance(other, Number):
            return Number(self_val + other.number, other.unit)
        elif isinstance(other, Boolean):
            other_val = 1 if other.val else 0
            return Number(self_val + other_val, None)
        return NotImplemented

    def __sub__(self, other: "Number | Boolean") -> "Number":
        from cadicalc.parsers.parser_definitions import Number

        self_val = 1 if self.val else 0
        if isinstance(other, Number):
            return Number(self_val - other.number, other.unit)
        elif isinstance(other, Boolean):
            other_val = 1 if other.val else 0
            return Number(self_val - other_val, None)
        return NotImplemented

    def __mul__(self, other: "Number | Boolean") -> "Number":
        from cadicalc.parsers.parser_definitions import Number

        self_val = 1 if self.val else 0
        if isinstance(other, Number):
            return Number(self_val * other.number, other.unit)
        elif isinstance(other, Boolean):
            other_val = 1 if other.val else 0
            return Number(self_val * other_val, None)
        return NotImplemented

    def __truediv__(self, other: "Number | Boolean") -> "Number":
        from cadicalc.parsers.parser_definitions import Number

        self_val = 1 if self.val else 0
        if isinstance(other, Number):
            return Number(self_val / other.number, other.unit)
        elif isinstance(other, Boolean):
            other_val = 1 if other.val else 0
            divisor = other_val if other_val != 0 else 1  # Avoid division by zero
            return Number(self_val / divisor, None)
        return NotImplemented

    def __pow__(self, other: "Number | Boolean") -> "Number":
        from cadicalc.parsers.parser_definitions import Number

        self_val = 1 if self.val else 0
        if isinstance(other, Number):
            return Number(self_val**other.number, other.unit)
        elif isinstance(other, Boolean):
            other_val = 1 if other.val else 0
            return Number(self_val**other_val, None)
        return NotImplemented

    def __mod__(self, other: "Number | Boolean") -> "Number":
        from cadicalc.parsers.parser_definitions import Number

        self_val = 1 if self.val else 0
        if isinstance(other, Number):
            return Number(self_val % other.number, other.unit)
        elif isinstance(other, Boolean):
            other_val = 1 if other.val else 0
            divisor = other_val if other_val != 0 else 1  # Avoid division by zero
            return Number(self_val % divisor, None)
        return NotImplemented

    # Logical operators - Boolean operations return Boolean
    def __and__(self, other: "Number | Boolean") -> "Boolean":
        if isinstance(other, Number):
            other_bool = bool(other.number)
        elif isinstance(other, Boolean):
            other_bool = other.val
        else:
            return NotImplemented
        return Boolean(self.val and other_bool)

    def __or__(self, other: "Number | Boolean") -> "Boolean":
        if isinstance(other, Number):
            other_bool = bool(other.number)
        elif isinstance(other, Boolean):
            other_bool = other.val
        else:
            return NotImplemented
        return Boolean(self.val or other_bool)

    # Comparison operators - return Boolean objects for type system consistency
    def __lt__(self, other: "Number | Boolean") -> "Boolean":
        self_val = 1 if self.val else 0
        if isinstance(other, Number):
            return Boolean(self_val < other.number)
        elif isinstance(other, Boolean):
            other_val = 1 if other.val else 0
            return Boolean(self_val < other_val)
        return NotImplemented

    def __le__(self, other: "Number | Boolean") -> "Boolean":
        self_val = 1 if self.val else 0
        if isinstance(other, Number):
            return Boolean(self_val <= other.number)
        elif isinstance(other, Boolean):
            other_val = 1 if other.val else 0
            return Boolean(self_val <= other_val)
        return NotImplemented

    def __gt__(self, other: "Number | Boolean") -> "Boolean":
        self_val = 1 if self.val else 0
        if isinstance(other, Number):
            return Boolean(self_val > other.number)
        elif isinstance(other, Boolean):
            other_val = 1 if other.val else 0
            return Boolean(self_val > other_val)
        return NotImplemented

    def __ge__(self, other: "Number | Boolean") -> "Boolean":
        self_val = 1 if self.val else 0
        if isinstance(other, Number):
            return Boolean(self_val >= other.number)
        elif isinstance(other, Boolean):
            other_val = 1 if other.val else 0
            return Boolean(self_val >= other_val)
        return NotImplemented

    def __eq__(self, other) -> "Boolean":
        if isinstance(other, Boolean):
            return Boolean(self.val == other.val)
        elif isinstance(other, Number):
            self_val = 1 if self.val else 0
            return Boolean(self_val == other.number)
        return NotImplemented

    def __ne__(self, other) -> "Boolean":
        result = self.__eq__(other)
        if result is NotImplemented:
            return result
        return Boolean(not result.val)

    # Unary operators
    def __neg__(self) -> "Number":
        from cadicalc.parsers.parser_definitions import Number

        self_val = 1 if self.val else 0
        return Number(-self_val, None)

    def __pos__(self) -> "Number":
        from cadicalc.parsers.parser_definitions import Number

        self_val = 1 if self.val else 0
        return Number(+self_val, None)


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
        case "%":
            return a % b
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


def get_required_parameters(expr: Expression):
    params = set()

    def _collect_identifiers(e):
        if isinstance(e, Identifier):
            params.add(e.ident)
        elif isinstance(e, Expression):
            _collect_identifiers(e.a)
            if e.b is not None:
                _collect_identifiers(e.b)
        elif isinstance(e, FunctionCall):
            # Collect parameters from function arguments
            for arg in e.args:
                _collect_identifiers(arg)
        elif isinstance(e, UnaryExpression):
            _collect_identifiers(e.operand)

    _collect_identifiers(expr)
    return params


def create_number_or_boolean(value, unit=None) -> Number | Boolean:
    if isinstance(value, bool):
        return Boolean(val=value)
    return Number(number=value, unit=unit)


def rule_to_function(rule: Rule) -> dict[str, Callable[..., float | bool] | list[str]]:
    logging.debug("Creating function for rule: %s", rule.ident.ident)

    def validate(
        **kwargs,
    ) -> Number | Boolean | Identifier | Expression | FunctionCall | list[Number] | list[Boolean]:
        # Import here to avoid circular import
        from .function_registry import get_registry

        registry = get_registry()
        return evaluate_expression(rule.expr, registry=registry, **kwargs)

    required_params = get_required_parameters(rule.expr)
    return {
        "function": validate,
        "parameters": list(required_params),
    }  # TODO check wether we want to return the parser types or raw


def rules_to_functions(
    rules: list[Rule],
) -> dict[str, dict[str, RuleFunction | list[str]]]:
    return {rule.ident.ident: rule_to_function(rule) for rule in rules}


# Add this function to handle number operands which is referenced in tests
def _handle_number_operands(op: str, a: Number, b: Number) -> Number | Boolean:
    """Handle operations between two Number operands."""
    # Check units compatibility
    if a.unit and b.unit:
        # For time units, convert to same base
        if _number_is_time_unit(a) and _number_is_time_unit(b):
            a_val = a.number
            b_val = _time_to_unit(value=b.number, _from=b.unit.unit.unit, to=a.unit.unit.unit)  # type: ignore
            result_val = map_op(op, a_val, b_val)
            return create_number_or_boolean(result_val, a.unit)
        # For other units, convert to base units
        else:
            a_val = convert_to_base_unit(a.number, a.unit.unit)
            b_val = convert_to_base_unit(b.number, b.unit.unit)
            result_val = map_op(op, a_val, b_val)
            return create_number_or_boolean(result_val, a.unit)  # For operations without units
    result_val = map_op(op, a.number, b.number)

    # Preserve unit for operations that should keep units (addition, subtraction)
    result_unit = a.unit if op in ("+", "-") and a.number != 0 else None
    return create_number_or_boolean(result_val, result_unit)


def _to_boolean_value(value: Number | Boolean) -> bool:
    """Convert a Number or Boolean to a boolean value."""
    if isinstance(value, Boolean):
        return value.val
    if isinstance(value, Number):
        return bool(value.number)
    raise ValueError(f"Cannot convert {type(value)} to boolean")


def _to_comparable_value(value: Number | Boolean) -> float | bool:
    """Convert a Number or Boolean to a comparable value."""
    if isinstance(value, Number):
        return value.number
    if isinstance(value, Boolean):
        return value.val
    raise ValueError(f"Cannot convert {type(value)} to comparable value")


def _handle_logical_operation(op: str, a: Number | Boolean, b: Number | Boolean) -> Boolean:
    """Handle logical operations (and, or) between Number/Boolean operands."""
    a_bool = _to_boolean_value(a)
    b_bool = _to_boolean_value(b)
    if op in ("and", "&"):
        return Boolean(a_bool and b_bool)
    else:  # or, |
        return Boolean(a_bool or b_bool)


def _handle_comparison_operation(op: str, a: Number | Boolean, b: Number | Boolean) -> Boolean:
    """Handle comparison operations between different types."""
    try:
        a_val = _to_comparable_value(a)
        b_val = _to_comparable_value(b)
        result = map_op(op, a_val, b_val)
        return Boolean(val=bool(result))
    except (ValueError, TypeError) as exc:
        # Cannot compare these types
        raise ValueError(f"Cannot compare {type(a)} and {type(b)} with operator {op}") from exc


def _handle_binary_operation(
    op: str, a: Number | Boolean, b: Number | Boolean
) -> Number | Boolean | Expression:
    """Handle binary operations between evaluated operands."""
    # Handle logical operations (and, or)
    if op in ("and", "&", "or", "|"):
        return _handle_logical_operation(op, a, b)

    # Handle operations between numbers
    if isinstance(a, Number) and isinstance(b, Number):
        return _handle_number_operands(op, a, b)

    # Handle operations between booleans
    if isinstance(a, Boolean) and isinstance(b, Boolean):
        result = map_op(op, a.val, b.val)
        # Return appropriate type based on the result
        if isinstance(result, bool):
            return Boolean(result)
        else:
            return Number(result, None)  # type: ignore

    # Handle mixed Number/Boolean operations
    if (isinstance(a, Number) and isinstance(b, Boolean)) or (
        isinstance(a, Boolean) and isinstance(b, Number)
    ):
        a_val = a.number if isinstance(a, Number) else a.val
        b_val = b.number if isinstance(b, Number) else b.val
        result = map_op(op, a_val, b_val)
        # Return appropriate type based on the result
        if isinstance(result, bool):
            return Boolean(result)
        else:
            return Number(result, None)  # type: ignore

    # Handle comparison operations between different types
    if op in ("<", ">", "<=", ">=", "=="):
        try:
            return _handle_comparison_operation(op, a, b)
        except ValueError:
            # Cannot compare these types - return unevaluated expression
            return Expression(a, op, b)  # type: ignore

    # Mixed types or unsupported operation - return unevaluated expression
    return Expression(a, op, b)  # type: ignore


def _has_unresolvable_identifiers(
    # TODO: fix to prevent kwargs key collision with __value
    __value: Number | Boolean | Identifier | Expression | FunctionCall,
    **kwargs: Number | Boolean | Identifier | Expression,
) -> bool:
    if isinstance(__value, Identifier):
        return __value.ident not in kwargs
    if isinstance(__value, Expression):
        # Recursively check if the expression contains unresolvable identifiers
        return _has_unresolvable_identifiers(__value.a, **kwargs) or (
            __value.b is not None and _has_unresolvable_identifiers(__value.b, **kwargs)
        )
    if isinstance(__value, FunctionCall):
        # Check if any argument contains unresolvable identifiers
        return any(_has_unresolvable_identifiers(arg, **kwargs) for arg in __value.args)
    return False  # If there are unresolvable identifiers, return Boolean(False)


def evaluate_expression(
    expr: Expression | Number | Boolean | Identifier | FunctionCall | ParseResults,
    registry: Optional["FunctionRegistry"] = None,
    **kwargs: Number | Boolean | Identifier | Expression,
) -> Number | Boolean | Identifier | Expression | FunctionCall | list[Number] | list[Boolean]:
    """Recursively evaluate an expression, resolving identifiers and performing operations.
    
    Args:
        expr: The expression to evaluate
        registry: Optional function registry for executing function calls
        **kwargs: Variable bindings for identifier resolution
    
    Returns:
        The evaluated result
    """
    # Handle ParseResults from pyparsing - convert to proper Expression objects
    if hasattr(expr, "as_list"):  # This is a ParseResults object
        # TODO investigate when ParseResults are passed here
        raise ValueError("Received a ParseResults object, which should not be passed directly.")

    # Defensive check for unexpected types
    if not isinstance(
        expr, (Expression, Number, Boolean, Identifier, UnaryExpression, FunctionCall)
    ):
        raise TypeError(f"Received unexpected type: {type(expr)} with value: {expr!r}")

    if isinstance(expr, (Number, Boolean)):
        return expr

    if isinstance(expr, Identifier):
        # Try to resolve the identifier from kwargs
        if expr.ident in kwargs:
            return kwargs[expr.ident]
        return expr

    # Handle function calls - execute through registry if available
    if isinstance(expr, FunctionCall):
        # Evaluate all arguments first
        evaluated_args = [evaluate_expression(arg, registry=registry, **kwargs) for arg in expr.args]
        func_call_with_evaluated_args = FunctionCall(name=expr.name, args=evaluated_args)
        
        # If registry is available, execute the function
        if registry is not None:
            try:
                result = registry.execute(func_call_with_evaluated_args, **kwargs)
                return result
            except Exception as e:
                logging.warning(
                    "Failed to execute function %s: %s. Returning unevaluated.",
                    expr.name,
                    e
                )
                return func_call_with_evaluated_args
        
        # No registry available, return the function call with evaluated arguments
        return func_call_with_evaluated_args

    # Handle unary expressions (like -0.085)
    if isinstance(expr, UnaryExpression):
        operand = evaluate_expression(expr.operand, registry=registry, **kwargs)
        if expr.op == "-":
            # For negative numbers, return a negative Number
            if isinstance(operand, Number):
                return Number(-operand.number, operand.unit)
            else:
                # For other types, try to negate the value
                return -operand
        elif expr.op == "+":
            # For positive numbers, return the operand as-is
            return operand
        else:
            raise ValueError(f"Unknown unary operator: {expr.op}")

    # expr must be an Expression at this point
    if expr.op is None:  # If the expression has no operator, it is a single operand
        assert expr.b is None
        return evaluate_expression(expr.a, registry=registry, **kwargs)

    assert expr.b is not None

    # Always recursively evaluate both operands first
    a = evaluate_expression(expr.a, registry=registry, **kwargs)
    b = evaluate_expression(expr.b, registry=registry, **kwargs)
    op = expr.op  # Check if we have unresolvable identifiers (missing from kwargs)

    # This means the rule fails when required parameters are missing
    if _has_unresolvable_identifiers(a, **kwargs) or _has_unresolvable_identifiers(b, **kwargs):
        return Boolean(False)

    # If both operands are Numbers or Booleans, apply the operation
    if isinstance(a, (Number, Boolean)) and isinstance(b, (Number, Boolean)):
        return _handle_binary_operation(op, a, b)

    # If we still have expressions, they might be evaluable - return unevaluated for now
    # This handles edge cases where expressions couldn't be fully reduced
    return Expression(a, op, b)


def to_base_value(value: Number | Boolean) -> float | bool:
    """Convert a Number or Boolean to its base value."""
    if isinstance(value, Number):
        return convert_to_base_unit(value.number, value.unit.unit) if value.unit else value.number
    if isinstance(value, Boolean):
        return value.val
    raise ValueError(f"Unsupported type for base value conversion: {type(value)}")
