"""
Type stubs for rs_parser - Rust-based rule parser with PyO3 bindings.

This module provides a high-performance parser for mathematical and logical
expressions with SI unit support, implemented in Rust.
"""

from typing import Optional, List, Callable, Any

class Identifier:
    """
    Represents an identifier (variable name).
    
    Attributes:
        ident: The identifier name as a string
    """
    ident: str
    
    def __init__(self, ident: str) -> None:
        """
        Create a new Identifier.
        
        Args:
            ident: The identifier name
        """
        ...
    
    def __str__(self) -> str:
        """Return the identifier name."""
        ...
    
    def __repr__(self) -> str:
        """Return a debug representation."""
        ...
    
    def human_readable(self, translator: Optional[Callable[[str], str]] = None) -> str:
        """
        Convert the identifier to a human-readable string.
        
        Args:
            translator: Optional translation function for i18n support
            
        Returns:
            Human-readable string representation
        """
        ...

class SiUnit:
    """
    Represents an SI unit with optional prefix.
    
    Attributes:
        unit: The base unit (g, L, m)
        prefix: Optional SI prefix (n, µ, m, k, M, G, etc.)
    """
    unit: str
    prefix: Optional[str]
    
    def __init__(self, unit: str, prefix: Optional[str] = None) -> None:
        """
        Create a new SiUnit.
        
        Args:
            unit: The base unit (g, L, m)
            prefix: Optional SI prefix
        """
        ...
    
    def __str__(self) -> str:
        """Return string representation (e.g., 'kg', 'mg', 'g')."""
        ...
    
    def __repr__(self) -> str:
        """Return a debug representation."""
        ...
    
    def human_readable(self, translator: Optional[Callable[[str], str]] = None) -> str:
        """
        Convert the unit to a human-readable string.
        
        Args:
            translator: Optional translation function for i18n support
            
        Returns:
            Human-readable string representation
        """
        ...

class TimeUnit:
    """
    Represents a time unit.
    
    Attributes:
        unit: The time unit (s, min, h, d, a)
    """
    unit: str
    
    def __init__(self, unit: str) -> None:
        """
        Create a new TimeUnit.
        
        Args:
            unit: The time unit (s, min, h, d, a)
        """
        ...
    
    def __str__(self) -> str:
        """Return the unit string."""
        ...
    
    def __repr__(self) -> str:
        """Return a debug representation."""
        ...
    
    def human_readable(self, translator: Optional[Callable[[str], str]] = None) -> str:
        """
        Convert the unit to a human-readable string.
        
        Args:
            translator: Optional translation function for i18n support
            
        Returns:
            Human-readable string representation
        """
        ...

class Unit:
    """
    Represents a measurement unit (wrapper for SiUnit or TimeUnit).
    
    Attributes:
        unit: The wrapped unit (SiUnit or TimeUnit)
    """
    unit: SiUnit | TimeUnit
    
    def __init__(self, unit: SiUnit | TimeUnit) -> None:
        """
        Create a new Unit.
        
        Args:
            unit: The wrapped unit (SiUnit or TimeUnit)
        """
        ...
    
    def __str__(self) -> str:
        """Return string representation of the unit."""
        ...
    
    def __repr__(self) -> str:
        """Return a debug representation."""
        ...
    
    def human_readable(self, translator: Optional[Callable[[str], str]] = None) -> str:
        """
        Convert the unit to a human-readable string.
        
        Args:
            translator: Optional translation function for i18n support
            
        Returns:
            Human-readable string representation
        """
        ...

class Number:
    """
    Represents a numeric value with optional unit.
    
    Attributes:
        number: The numeric value (float)
        unit: Optional measurement unit
    """
    number: float
    unit: Optional[Unit]
    
    def __init__(self, number: float, unit: Optional[Unit] = None) -> None:
        """
        Create a new Number.
        
        Args:
            number: The numeric value
            unit: Optional measurement unit
        """
        ...
    
    def __str__(self) -> str:
        """Return string representation (e.g., '5.0', '5.0 kg')."""
        ...
    
    def __repr__(self) -> str:
        """Return a debug representation."""
        ...
    
    def human_readable(self, translator: Optional[Callable[[str], str]] = None) -> str:
        """
        Convert the number to a human-readable string.
        
        Args:
            translator: Optional translation function for i18n support
            
        Returns:
            Human-readable string representation
        """
        ...

class Boolean:
    """
    Represents a boolean value.
    
    Attributes:
        val: The boolean value
    """
    val: bool
    
    @property
    def value(self) -> bool:
        """Return the boolean value."""
        ...
    
    @property
    def number(self) -> float:
        """Return numeric representation (1.0 for True, 0.0 for False)."""
        ...
    
    def __init__(self, val: bool) -> None:
        """
        Create a new Boolean.
        
        Args:
            val: The boolean value
        """
        ...
    
    def __str__(self) -> str:
        """Return 'true' or 'false'."""
        ...
    
    def __repr__(self) -> str:
        """Return a debug representation."""
        ...
    
    def human_readable(self, translator: Optional[Callable[[str], str]] = None) -> str:
        """
        Convert the boolean to a human-readable string.
        
        Args:
            translator: Optional translation function for i18n support
            
        Returns:
            Human-readable string representation (e.g., 'true', 'false')
        """
        ...

class FunctionCall:
    """
    Represents a function call with arguments.
    
    Attributes:
        name: Function name
        args: List of arguments (can be Expressions, Numbers, Booleans, Identifiers, or FunctionCalls)
    """
    name: str
    args: List[Any]  # List[Expression | Number | Boolean | Identifier | FunctionCall]
    
    def __init__(self, name: str, args: List[Any]) -> None:
        """
        Create a new FunctionCall.
        
        Args:
            name: Function name
            args: List of arguments
        """
        ...
    
    def __str__(self) -> str:
        """Return string representation (e.g., 'max(a, b, c)')."""
        ...
    
    def __repr__(self) -> str:
        """Return a debug representation."""
        ...
    
    def human_readable(self, translator: Optional[Callable[[str], str]] = None) -> str:
        """
        Convert the function call to a human-readable string.
        
        Args:
            translator: Optional translation function for i18n support
            
        Returns:
            Human-readable string representation
        """
        ...

class Expression:
    """
    Represents a binary expression (operator with two operands).
    
    Attributes:
        a: Left operand (can be Expression, Number, Boolean, Identifier, or FunctionCall)
        op: Operator string (e.g., '+', '-', '*', '/', '^', '%', '<', '>', '<=', '>=', '==', '!=', 'and', 'or')
        b: Right operand (can be Expression, Number, Boolean, Identifier, or FunctionCall)
    """
    a: Any  # Expression | Number | Boolean | Identifier | FunctionCall
    op: Optional[str]
    b: Optional[Any]  # Optional[Expression | Number | Boolean | Identifier | FunctionCall]
    
    def __init__(
        self,
        a: Any,
        op: Optional[str] = None,
        b: Optional[Any] = None
    ) -> None:
        """
        Create a new Expression.
        
        Args:
            a: Left operand
            op: Optional operator
            b: Optional right operand
        """
        ...
    
    def __str__(self) -> str:
        """Return string representation (e.g., 'age >= 35')."""
        ...
    
    def __repr__(self) -> str:
        """Return a debug representation."""
        ...
    
    def human_readable(self, translator: Optional[Callable[[str], str]] = None) -> str:
        """
        Convert the expression to a human-readable string.
        
        Args:
            translator: Optional translation function for i18n support
            
        Returns:
            Human-readable string representation
        """
        ...

class UnaryExpression:
    """
    Represents a unary expression (operator with one operand).
    
    Attributes:
        op: Operator string (e.g., '-', '+', 'not', '~')
        operand: The operand (can be Expression, Number, Boolean, Identifier, or FunctionCall)
    """
    op: str
    operand: Any  # Expression | Number | Boolean | Identifier | FunctionCall
    
    def __init__(self, op: str, operand: Any) -> None:
        """
        Create a new UnaryExpression.
        
        Args:
            op: Operator string
            operand: The operand
        """
        ...
    
    def __str__(self) -> str:
        """Return string representation (e.g., '- 5')."""
        ...
    
    def __repr__(self) -> str:
        """Return a debug representation."""
        ...
    
    def human_readable(self, translator: Optional[Callable[[str], str]] = None) -> str:
        """
        Convert the unary expression to a human-readable string.
        
        Args:
            translator: Optional translation function for i18n support
            
        Returns:
            Human-readable string representation
        """
        ...

class Rule:
    """
    Represents a complete rule with identifier and expression.
    
    A rule has the format: identifier: expression
    For example: age_valid: age >= 35 and age <= 88
    
    Attributes:
        ident: The rule identifier (Identifier object)
        expr: The rule expression (Expression object)
    """
    ident: Identifier
    expr: Expression
    
    def __init__(self, ident: Identifier, expr: Expression) -> None:
        """
        Create a new Rule.
        
        Args:
            ident: The rule identifier
            expr: The rule expression
        """
        ...
    
    def __str__(self) -> str:
        """Return string representation (e.g., 'age_valid: age >= 35')."""
        ...
    
    def __repr__(self) -> str:
        """Return a debug representation."""
        ...

def parse_rules_string(rule_string: str) -> List[Rule]:
    """
    Parse a string containing one or more rules.
    
    This is the main entry point for parsing rules. It parses the input string
    and returns a list of Rule objects that match the Python parser API.
    
    The parser supports:
    - Numbers with SI units and prefixes (e.g., 42.5kg, 10ms)
    - Boolean values (true/false)
    - Identifiers with dot notation (e.g., patient.age.value)
    - Function calls with arguments (e.g., max(a, b, c))
    - Binary operators: +, -, *, /, ^, %, <, >, <=, >=, ==, !=, and, or
    - Unary operators: -, +, not, ~
    - Comments starting with #
    - Multiple rules (one per line or separated by newlines)
    
    Args:
        rule_string: String containing rules in the format "identifier: expression"
                    Can contain multiple rules separated by newlines.
                    Lines starting with # are treated as comments.
    
    Returns:
        A list of Rule objects, each containing an identifier and expression.
    
    Raises:
        ValueError: If the input contains syntax errors or cannot be parsed.
    
    Examples:
        >>> rules = parse_rules_string("age_valid: age >= 35")
        >>> print(rules[0].ident.ident)
        'age_valid'
        
        >>> rules = parse_rules_string('''
        ... # Age validation
        ... age_valid: age >= 35 and age <= 88
        ... 
        ... # LVEF validation
        ... lvef_valid: lvef >= 10 and lvef <= 71
        ... ''')
        >>> len(rules)
        2
        
        >>> rules = parse_rules_string("dose: 2.5mg")
        >>> print(rules[0].expr.a.number)
        2.5
        >>> print(rules[0].expr.a.unit.unit.unit)
        'g'
    """
    ...
