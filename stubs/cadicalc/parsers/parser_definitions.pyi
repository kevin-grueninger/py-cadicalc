from dataclasses import dataclass
from typing import Any, Callable, Generic, TypeVar

from _typeshed import Incomplete
from pyparsing import ParseResults
from typing_extensions import Literal

SiPrefix: Incomplete
SiUnitLiteral: Incomplete
TimeLiteral: Incomplete
Operator: Incomplete
RuleFunction = Callable[..., float | bool]

@dataclass
class PackedRuleFunction:
    """Contains the rulefunction and required parameters."""

    identifier: str
    function: RuleFunction
    parameters: list[str]
    def __call__(self, *args: Any, **kwds: Any) -> Any: ...

def convert_to_base_unit(value: float | int, unit: SiUnit | TimeUnit) -> float | int:
    """Convert a value to base unit from the specified unit."""

def convert_from_base_unit(value: float | int, unit: SiUnit | TimeUnit) -> float | int:
    """Convert a value from base unit to the specified unit."""

class HumanReadable:
    """Base class for human-readable objects."""
    def human_readable(self, translator: Callable[[str], str]) -> str:
        """Convert the object to a human-readable string using the provided translator."""

@dataclass
class Identifier(HumanReadable):
    ident: str
    def human_readable(self, translator: Callable[[str], str]) -> str: ...

@dataclass
class SiUnit(HumanReadable):
    prefix: SiPrefix | None
    unit: SiUnitLiteral
    def human_readable(self, translator: Callable[[str], str]) -> str: ...

T = TypeVar("T")

@dataclass
class Prefixed(Generic[T]):
    prefix: SiPrefix
    value: T

@dataclass
class TimeUnit:
    unit: TimeLiteral | Prefixed[Literal["s"]]

@dataclass
class Unit:
    unit: SiUnit | TimeUnit

@dataclass
class Number(HumanReadable):
    number: int | float
    unit: Unit | None
    @property
    def value(self) -> int | float: ...
    def human_readable(self, translator: Callable[[str], str]) -> str:
        """Convert the number to a human-readable string."""

@dataclass
class Function:
    name: str
    parameters: list[str]
    return_type: type

@dataclass
class Expression(HumanReadable):
    a: Expression | Number | Boolean | Identifier
    op: Operator | None = ...
    b: Expression | Number | Boolean | Identifier | None = ...
    def human_readable(self, translator: Callable[[str], str] = ...) -> str:
        """We need to only translate identifiers."""

@dataclass
class UnaryExpression(HumanReadable):
    """Unary expression with an operator and a single operand."""

    op: Operator
    operand: Expression | Number | Boolean | Identifier
    def human_readable(self, translator: Callable[[str], str]) -> str: ...

@dataclass
class Rule:
    ident: Identifier
    expr: Expression

@dataclass
class Boolean(HumanReadable):
    val: bool
    @property
    def value(self) -> bool: ...
    def human_readable(self, translator: Callable[[str], str]) -> str:
        """Convert the boolean to a human-readable string."""

def map_op(op: str, a: float | bool, b: float | bool) -> float | bool: ...
def get_required_parameters(expr: Expression): ...
def create_number_or_boolean(value, unit: Incomplete | None = None) -> Number | Boolean: ...
def rule_to_function(rule: Rule) -> dict[str, Callable[..., float | bool] | list[str]]: ...
def rules_to_functions(rules: list[Rule]) -> dict[str, dict[str, RuleFunction | list[str]]]: ...
def evaluate_expression(
    expr: Expression | Number | Boolean | Identifier | ParseResults,
    **kwargs: Number | Boolean | Identifier | Expression,
) -> Number | Boolean | Identifier | Expression:
    """Recursively evaluate an expression, resolving identifiers and performing operations."""

def to_base_value(value: Number | Boolean) -> float | bool:
    """Convert a Number or Boolean to its base value."""
