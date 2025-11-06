"""Function registry for parser function calls.

This module provides:
- FunctionRegistry: Registry mapping function names to implementations
- Built-in vector arithmetic functions
- Function signature validation
"""

import logging
from typing import Any, Callable, Optional

from .parser_definitions import Boolean, Expression, FunctionCall, Identifier, Number

# Type alias for function implementations
FunctionImpl = Callable[..., Number | Boolean | list[Number] | list[Boolean]]


class FunctionRegistry:
    """Registry for managing function implementations."""

    def __init__(self):
        """Initialize the function registry with built-in functions."""
        self._functions: dict[str, FunctionImpl] = {}
        self._register_builtin_functions()

    def _register_builtin_functions(self) -> None:
        """Register all built-in functions."""
        # Vector arithmetic functions
        self.register("dot", vector_dot_product)
        self.register("multiply", vector_multiply)
        self.register("sum", vector_sum)
        self.register("mean", vector_mean)
        self.register("max", vector_max)
        self.register("min", vector_min)
        self.register("length", vector_length)

        # Scalar functions
        self.register("abs", scalar_abs)
        self.register("round", scalar_round)
        self.register("exp", scalar_exp)
        self.register("log", scalar_log)
        self.register("pow", scalar_pow)
        self.register("sqrt", scalar_sqrt)

    def register(self, name: str, func: FunctionImpl) -> None:
        """Register a function with the given name.

        Args:
            name: The function name to register
            func: The function implementation

        Raises:
            ValueError: If the function name is already registered
        """
        if name in self._functions:
            logging.warning(f"Overwriting existing function: {name}")
        self._functions[name] = func
        logging.debug(f"Registered function: {name}")

    def unregister(self, name: str) -> None:
        """Unregister a function.

        Args:
            name: The function name to unregister

        Raises:
            KeyError: If the function name is not registered
        """
        if name not in self._functions:
            raise KeyError(f"Function not registered: {name}")
        del self._functions[name]
        logging.debug(f"Unregistered function: {name}")

    def get(self, name: str) -> Optional[FunctionImpl]:
        """Get a function implementation by name.

        Args:
            name: The function name

        Returns:
            The function implementation, or None if not found
        """
        return self._functions.get(name)

    def has(self, name: str) -> bool:
        """Check if a function is registered.

        Args:
            name: The function name

        Returns:
            True if the function is registered, False otherwise
        """
        return name in self._functions

    def list_functions(self) -> list[str]:
        """Get a list of all registered function names.

        Returns:
            List of function names
        """
        return sorted(self._functions.keys())

    def execute(
        self, func_call: FunctionCall, **kwargs: Number | Boolean | Identifier | Expression
    ) -> Number | Boolean | list[Number] | list[Boolean]:
        """Execute a function call with the given arguments.

        Args:
            func_call: The FunctionCall object to execute
            **kwargs: Additional context for evaluating identifiers

        Returns:
            The result of the function execution

        Raises:
            ValueError: If the function is not registered or arguments are invalid
        """
        if not self.has(func_call.name):
            raise ValueError(f"Unknown function: {func_call.name}")

        func = self._functions[func_call.name]

        # Convert arguments to the appropriate types
        args = self._prepare_arguments(func_call.args, **kwargs)

        try:
            result = func(*args)
            logging.debug(f"Executed function {func_call.name} with result: {result}")
            return result
        except Exception as e:
            raise ValueError(
                f"Error executing function {func_call.name} with args {args}: {e}"
            ) from e

    def _prepare_arguments(
        self, args: list[Any], **kwargs: Number | Boolean | Identifier | Expression
    ) -> list[Any]:
        """Prepare arguments for function execution.

        Args:
            args: List of argument values
            **kwargs: Context for evaluating identifiers

        Returns:
            List of prepared arguments
        """
        from .parser_definitions import evaluate_expression

        prepared = []
        for arg in args:
            # If it's an identifier and we have a value for it, use that value
            if isinstance(arg, Identifier) and arg.ident in kwargs:
                prepared.append(kwargs[arg.ident])
            # If it's an expression or identifier, evaluate it
            elif isinstance(arg, (Expression, Identifier)):
                evaluated = evaluate_expression(arg, registry=self, **kwargs)
                prepared.append(evaluated)
            # Otherwise, use the argument as-is
            else:
                prepared.append(arg)

        return prepared


# Global singleton registry instance
_global_registry: Optional[FunctionRegistry] = None


def get_registry() -> FunctionRegistry:
    """Get the global function registry instance.

    Returns:
        The global FunctionRegistry instance
    """
    global _global_registry
    if _global_registry is None:
        _global_registry = FunctionRegistry()
    return _global_registry


# ============================================================================
# Built-in Vector Arithmetic Functions
# ============================================================================


def _extract_numbers(args: list[Any]) -> list[float]:
    """Extract numeric values from arguments.

    Args:
        args: List of Number or Boolean objects

    Returns:
        List of float values

    Raises:
        ValueError: If arguments cannot be converted to numbers
    """
    numbers = []
    for arg in args:
        if isinstance(arg, Number):
            numbers.append(arg.number)
        elif isinstance(arg, Boolean):
            numbers.append(1.0 if arg.val else 0.0)
        else:
            raise ValueError(f"Expected Number or Boolean, got {type(arg)}")
    return numbers


def _to_number_list(values: list[float | int]) -> list[Number]:
    """Convert a list of numeric values to Number objects.

    Args:
        values: List of numeric values

    Returns:
        List of Number objects
    """
    return [Number(number=float(v), unit=None) for v in values]


def vector_dot_product(*args: Number | Boolean) -> Number:
    """Calculate the dot product of two vectors.

    Args:
        *args: Two arguments, each representing a vector
               Can be either:
               - Two individual Numbers (treated as 1-element vectors)
               - Lists of Numbers

    Returns:
        Number: The dot product result

    Raises:
        ValueError: If arguments are invalid or vectors have different lengths

    Examples:
        dot([1, 2, 3], [4, 5, 6]) = 1*4 + 2*5 + 3*6 = 32
    """
    if len(args) != 2:
        raise ValueError(f"dot() requires exactly 2 arguments, got {len(args)}")

    # Extract vectors
    vec1 = _extract_numbers([args[0]] if not isinstance(args[0], list) else args[0])
    vec2 = _extract_numbers([args[1]] if not isinstance(args[1], list) else args[1])

    if len(vec1) != len(vec2):
        raise ValueError(f"Vectors must have the same length: {len(vec1)} != {len(vec2)}")

    # Calculate dot product
    result = sum(a * b for a, b in zip(vec1, vec2))

    return Number(number=result, unit=None)


def vector_multiply(*args: Number | Boolean) -> list[Number]:
    """Perform element-wise multiplication of vectors.

    Args:
        *args: Two or more vectors to multiply

    Returns:
        List of Numbers representing the element-wise product

    Raises:
        ValueError: If arguments are invalid or vectors have different lengths

    Examples:
        multiply([1, 2, 3], [4, 5, 6]) = [4, 10, 18]
    """
    if len(args) < 2:
        raise ValueError(f"multiply() requires at least 2 arguments, got {len(args)}")

    # Extract all vectors
    vectors = []
    for arg in args:
        vec = _extract_numbers([arg] if not isinstance(arg, list) else arg)
        vectors.append(vec)

    # Check all vectors have the same length
    length = len(vectors[0])
    if not all(len(v) == length for v in vectors):
        raise ValueError("All vectors must have the same length")

    # Perform element-wise multiplication
    result = vectors[0].copy()
    for vec in vectors[1:]:
        result = [a * b for a, b in zip(result, vec)]

    return _to_number_list(result)


def vector_sum(*args: Number | Boolean) -> Number:
    """Calculate the sum of all elements in one or more vectors.

    Args:
        *args: One or more vectors or individual numbers

    Returns:
        Number: The sum of all elements

    Examples:
        sum([1, 2, 3]) = 6
        sum(1, 2, 3) = 6
        sum([1, 2], [3, 4]) = 10
    """
    total = 0.0

    for arg in args:
        if isinstance(arg, list):
            numbers = _extract_numbers(arg)
            total += sum(numbers)
        else:
            numbers = _extract_numbers([arg])
            total += numbers[0]

    return Number(number=total, unit=None)


def vector_mean(*args: Number | Boolean) -> Number:
    """Calculate the mean (average) of all elements.

    Args:
        *args: One or more vectors or individual numbers

    Returns:
        Number: The mean value

    Raises:
        ValueError: If no arguments are provided

    Examples:
        mean([1, 2, 3]) = 2.0
        mean(1, 2, 3) = 2.0
    """
    total = 0.0
    count = 0

    for arg in args:
        if isinstance(arg, list):
            numbers = _extract_numbers(arg)
            total += sum(numbers)
            count += len(numbers)
        else:
            numbers = _extract_numbers([arg])
            total += numbers[0]
            count += 1

    if count == 0:
        raise ValueError("mean() requires at least one element")

    return Number(number=total / count, unit=None)


def vector_max(*args: Number | Boolean) -> Number:
    """Find the maximum value across all elements.

    Args:
        *args: One or more vectors or individual numbers

    Returns:
        Number: The maximum value

    Raises:
        ValueError: If no arguments are provided

    Examples:
        max([1, 2, 3]) = 3
        max(1, 5, 3) = 5
    """
    all_numbers = []

    for arg in args:
        if isinstance(arg, list):
            all_numbers.extend(_extract_numbers(arg))
        else:
            all_numbers.extend(_extract_numbers([arg]))

    if not all_numbers:
        raise ValueError("max() requires at least one element")

    return Number(number=max(all_numbers), unit=None)


def vector_min(*args: Number | Boolean) -> Number:
    """Find the minimum value across all elements.

    Args:
        *args: One or more vectors or individual numbers

    Returns:
        Number: The minimum value

    Raises:
        ValueError: If no arguments are provided

    Examples:
        min([1, 2, 3]) = 1
        min(5, 1, 3) = 1
    """
    all_numbers = []

    for arg in args:
        if isinstance(arg, list):
            all_numbers.extend(_extract_numbers(arg))
        else:
            all_numbers.extend(_extract_numbers([arg]))

    if not all_numbers:
        raise ValueError("min() requires at least one element")

    return Number(number=min(all_numbers), unit=None)


def vector_length(*args: Number | Boolean) -> Number:
    """Calculate the length (number of elements) of a vector.

    Args:
        *args: A single vector argument

    Returns:
        Number: The length of the vector

    Raises:
        ValueError: If number of arguments is not 1

    Examples:
        length([1, 2, 3]) = 3
    """
    if len(args) != 1:
        raise ValueError(f"length() requires exactly 1 argument, got {len(args)}")

    arg = args[0]
    if isinstance(arg, list):
        return Number(number=float(len(arg)), unit=None)
    else:
        # Single element
        return Number(number=1.0, unit=None)


# ============================================================================
# Built-in Scalar Functions
# ============================================================================


def scalar_abs(*args: Number | Boolean) -> Number:
    """Calculate the absolute value.

    Args:
        *args: A single numeric argument

    Returns:
        Number: The absolute value

    Raises:
        ValueError: If number of arguments is not 1

    Examples:
        abs(-5) = 5
        abs(3) = 3
    """
    if len(args) != 1:
        raise ValueError(f"abs() requires exactly 1 argument, got {len(args)}")

    numbers = _extract_numbers([args[0]])
    return Number(number=abs(numbers[0]), unit=None)


def scalar_round(*args: Number | Boolean) -> Number:
    """Round a number to the nearest integer or specified decimal places.

    Args:
        *args: One or two arguments:
               - First: the number to round
               - Second (optional): number of decimal places (default: 0)

    Returns:
        Number: The rounded value

    Raises:
        ValueError: If number of arguments is invalid

    Examples:
        round(3.7) = 4
        round(3.14159, 2) = 3.14
    """
    if len(args) not in (1, 2):
        raise ValueError(f"round() requires 1 or 2 arguments, got {len(args)}")

    numbers = _extract_numbers([args[0]])
    value = numbers[0]

    if len(args) == 2:
        decimals = int(_extract_numbers([args[1]])[0])
        result = round(value, decimals)
    else:
        result = round(value)

    return Number(number=result, unit=None)


def scalar_exp(*args: Number | Boolean) -> Number:
    """Calculate e raised to the power of x (exponential function).

    Args:
        *args: A single numeric argument (the exponent)

    Returns:
        Number: e^x

    Raises:
        ValueError: If number of arguments is not 1

    Examples:
        exp(0) = 1
        exp(1) = 2.718...
        exp(2) = 7.389...
    """
    import math

    if len(args) != 1:
        raise ValueError(f"exp() requires exactly 1 argument, got {len(args)}")

    numbers = _extract_numbers([args[0]])
    return Number(number=math.exp(numbers[0]), unit=None)


def scalar_log(*args: Number | Boolean) -> Number:
    """Calculate the natural logarithm (base e).

    Args:
        *args: A single positive numeric argument

    Returns:
        Number: ln(x)

    Raises:
        ValueError: If number of arguments is not 1 or value <= 0

    Examples:
        log(1) = 0
        log(2.718...) = 1
        log(10) = 2.302...
    """
    import math

    if len(args) != 1:
        raise ValueError(f"log() requires exactly 1 argument, got {len(args)}")

    numbers = _extract_numbers([args[0]])
    value = numbers[0]

    if value <= 0:
        raise ValueError(f"log() requires positive argument, got {value}")

    return Number(number=math.log(value), unit=None)


def scalar_pow(*args: Number | Boolean) -> Number:
    """Calculate x raised to the power of y.

    Args:
        *args: Two numeric arguments (base and exponent)

    Returns:
        Number: base^exponent

    Raises:
        ValueError: If number of arguments is not 2

    Examples:
        pow(2, 3) = 8
        pow(10, 2) = 100
        pow(4, 0.5) = 2
    """
    if len(args) != 2:
        raise ValueError(f"pow() requires exactly 2 arguments, got {len(args)}")

    numbers = _extract_numbers([args[0], args[1]])
    base = numbers[0]
    exponent = numbers[1]

    return Number(number=base**exponent, unit=None)


def scalar_sqrt(*args: Number | Boolean) -> Number:
    """Calculate the square root.

    Args:
        *args: A single non-negative numeric argument

    Returns:
        Number: sqrt(x)

    Raises:
        ValueError: If number of arguments is not 1 or value < 0

    Examples:
        sqrt(4) = 2
        sqrt(9) = 3
        sqrt(2) = 1.414...
    """
    import math

    if len(args) != 1:
        raise ValueError(f"sqrt() requires exactly 1 argument, got {len(args)}")

    numbers = _extract_numbers([args[0]])
    value = numbers[0]

    if value < 0:
        raise ValueError(f"sqrt() requires non-negative argument, got {value}")

    return Number(number=math.sqrt(value), unit=None)
