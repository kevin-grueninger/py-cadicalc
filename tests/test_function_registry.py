"""Tests for the function registry and built-in functions."""

import pytest

from cadicalc.parsers.function_registry import (
    FunctionRegistry,
    get_registry,
    scalar_abs,
    scalar_round,
    vector_dot_product,
    vector_length,
    vector_max,
    vector_mean,
    vector_min,
    vector_multiply,
    vector_sum,
)
from cadicalc.parsers.parser_definitions import Boolean, FunctionCall, Identifier, Number


class TestFunctionRegistry:
    """Tests for the FunctionRegistry class."""

    def test_registry_initialization(self):
        """Test that registry initializes with built-in functions."""
        registry = FunctionRegistry()
        
        # Check that built-in functions are registered
        assert registry.has("dot")
        assert registry.has("multiply")
        assert registry.has("sum")
        assert registry.has("mean")
        assert registry.has("max")
        assert registry.has("min")
        assert registry.has("length")
        assert registry.has("abs")
        assert registry.has("round")

    def test_list_functions(self):
        """Test listing all registered functions."""
        registry = FunctionRegistry()
        functions = registry.list_functions()
        
        assert "dot" in functions
        assert "sum" in functions
        assert len(functions) >= 9  # At least the built-in functions

    def test_register_custom_function(self):
        """Test registering a custom function."""
        registry = FunctionRegistry()
        
        def custom_func(x: Number) -> Number:
            return Number(number=x.number * 2, unit=None)
        
        registry.register("double", custom_func)
        assert registry.has("double")
        assert registry.get("double") == custom_func

    def test_unregister_function(self):
        """Test unregistering a function."""
        registry = FunctionRegistry()
        
        def temp_func(x: Number) -> Number:
            return x
        
        registry.register("temp", temp_func)
        assert registry.has("temp")
        
        registry.unregister("temp")
        assert not registry.has("temp")

    def test_unregister_nonexistent_function(self):
        """Test unregistering a non-existent function raises KeyError."""
        registry = FunctionRegistry()
        
        with pytest.raises(KeyError):
            registry.unregister("nonexistent")

    def test_execute_function_call(self):
        """Test executing a function call through the registry."""
        registry = FunctionRegistry()
        
        # Create a function call: sum(1, 2, 3)
        func_call = FunctionCall(
            name="sum",
            args=[Number(1, None), Number(2, None), Number(3, None)]
        )
        
        result = registry.execute(func_call)
        assert isinstance(result, Number)
        assert result.number == 6.0

    def test_execute_unknown_function(self):
        """Test executing unknown function raises ValueError."""
        registry = FunctionRegistry()
        
        func_call = FunctionCall(name="unknown", args=[])
        
        with pytest.raises(ValueError, match="Unknown function"):
            registry.execute(func_call)

    def test_global_registry_singleton(self):
        """Test that get_registry returns the same instance."""
        registry1 = get_registry()
        registry2 = get_registry()
        
        assert registry1 is registry2


class TestVectorDotProduct:
    """Tests for the dot product function."""

    def test_dot_product_basic(self):
        """Test basic dot product calculation."""
        vec1 = [Number(1, None), Number(2, None), Number(3, None)]
        vec2 = [Number(4, None), Number(5, None), Number(6, None)]
        
        result = vector_dot_product(vec1, vec2)
        
        # 1*4 + 2*5 + 3*6 = 4 + 10 + 18 = 32
        assert isinstance(result, Number)
        assert result.number == 32.0

    def test_dot_product_single_elements(self):
        """Test dot product with single element vectors."""
        result = vector_dot_product(Number(5, None), Number(3, None))
        
        assert isinstance(result, Number)
        assert result.number == 15.0

    def test_dot_product_wrong_argument_count(self):
        """Test dot product with wrong number of arguments."""
        with pytest.raises(ValueError, match="requires exactly 2 arguments"):
            vector_dot_product(Number(1, None))

    def test_dot_product_different_lengths(self):
        """Test dot product with vectors of different lengths."""
        vec1 = [Number(1, None), Number(2, None)]
        vec2 = [Number(1, None), Number(2, None), Number(3, None)]
        
        with pytest.raises(ValueError, match="same length"):
            vector_dot_product(vec1, vec2)

    def test_dot_product_with_booleans(self):
        """Test dot product with boolean values (converted to 0/1)."""
        vec1 = [Boolean(True), Boolean(False), Boolean(True)]
        vec2 = [Number(2, None), Number(3, None), Number(4, None)]
        
        result = vector_dot_product(vec1, vec2)
        
        # 1*2 + 0*3 + 1*4 = 2 + 0 + 4 = 6
        assert result.number == 6.0


class TestVectorMultiply:
    """Tests for element-wise vector multiplication."""

    def test_multiply_two_vectors(self):
        """Test multiplying two vectors element-wise."""
        vec1 = [Number(1, None), Number(2, None), Number(3, None)]
        vec2 = [Number(4, None), Number(5, None), Number(6, None)]
        
        result = vector_multiply(vec1, vec2)
        
        assert isinstance(result, list)
        assert len(result) == 3
        assert result[0].number == 4.0
        assert result[1].number == 10.0
        assert result[2].number == 18.0

    def test_multiply_three_vectors(self):
        """Test multiplying three vectors element-wise."""
        vec1 = [Number(2, None), Number(3, None)]
        vec2 = [Number(4, None), Number(5, None)]
        vec3 = [Number(1, None), Number(2, None)]
        
        result = vector_multiply(vec1, vec2, vec3)
        
        # [2*4*1, 3*5*2] = [8, 30]
        assert result[0].number == 8.0
        assert result[1].number == 30.0

    def test_multiply_insufficient_arguments(self):
        """Test multiply with insufficient arguments."""
        with pytest.raises(ValueError, match="requires at least 2 arguments"):
            vector_multiply(Number(1, None))

    def test_multiply_different_lengths(self):
        """Test multiply with different length vectors."""
        vec1 = [Number(1, None), Number(2, None)]
        vec2 = [Number(1, None), Number(2, None), Number(3, None)]
        
        with pytest.raises(ValueError, match="same length"):
            vector_multiply(vec1, vec2)


class TestVectorSum:
    """Tests for vector sum function."""

    def test_sum_single_vector(self):
        """Test sum of a single vector."""
        vec = [Number(1, None), Number(2, None), Number(3, None)]
        
        result = vector_sum(vec)
        
        assert isinstance(result, Number)
        assert result.number == 6.0

    def test_sum_individual_numbers(self):
        """Test sum of individual numbers."""
        result = vector_sum(Number(1, None), Number(2, None), Number(3, None))
        
        assert result.number == 6.0

    def test_sum_multiple_vectors(self):
        """Test sum of multiple vectors."""
        vec1 = [Number(1, None), Number(2, None)]
        vec2 = [Number(3, None), Number(4, None)]
        
        result = vector_sum(vec1, vec2)
        
        # 1 + 2 + 3 + 4 = 10
        assert result.number == 10.0

    def test_sum_mixed_arguments(self):
        """Test sum with mixed vectors and scalars."""
        vec = [Number(1, None), Number(2, None)]
        scalar = Number(3, None)
        
        result = vector_sum(vec, scalar)
        
        assert result.number == 6.0


class TestVectorMean:
    """Tests for vector mean function."""

    def test_mean_single_vector(self):
        """Test mean of a single vector."""
        vec = [Number(1, None), Number(2, None), Number(3, None)]
        
        result = vector_mean(vec)
        
        assert isinstance(result, Number)
        assert result.number == 2.0

    def test_mean_individual_numbers(self):
        """Test mean of individual numbers."""
        result = vector_mean(Number(2, None), Number(4, None), Number(6, None))
        
        assert result.number == 4.0

    def test_mean_no_arguments(self):
        """Test mean with no elements raises error."""
        with pytest.raises(ValueError, match="requires at least one element"):
            vector_mean()


class TestVectorMaxMin:
    """Tests for vector max and min functions."""

    def test_max_single_vector(self):
        """Test max of a single vector."""
        vec = [Number(1, None), Number(5, None), Number(3, None)]
        
        result = vector_max(vec)
        
        assert isinstance(result, Number)
        assert result.number == 5.0

    def test_max_individual_numbers(self):
        """Test max of individual numbers."""
        result = vector_max(Number(1, None), Number(5, None), Number(3, None))
        
        assert result.number == 5.0

    def test_min_single_vector(self):
        """Test min of a single vector."""
        vec = [Number(1, None), Number(5, None), Number(3, None)]
        
        result = vector_min(vec)
        
        assert result.number == 1.0

    def test_min_individual_numbers(self):
        """Test min of individual numbers."""
        result = vector_min(Number(1, None), Number(5, None), Number(3, None))
        
        assert result.number == 1.0

    def test_max_no_arguments(self):
        """Test max with no elements raises error."""
        with pytest.raises(ValueError, match="requires at least one element"):
            vector_max()

    def test_min_no_arguments(self):
        """Test min with no elements raises error."""
        with pytest.raises(ValueError, match="requires at least one element"):
            vector_min()


class TestVectorLength:
    """Tests for vector length function."""

    def test_length_of_vector(self):
        """Test length of a vector."""
        vec = [Number(1, None), Number(2, None), Number(3, None)]
        
        result = vector_length(vec)
        
        assert isinstance(result, Number)
        assert result.number == 3.0

    def test_length_of_scalar(self):
        """Test length of a single element."""
        result = vector_length(Number(42, None))
        
        assert result.number == 1.0

    def test_length_wrong_argument_count(self):
        """Test length with wrong number of arguments."""
        with pytest.raises(ValueError, match="requires exactly 1 argument"):
            vector_length(Number(1, None), Number(2, None))


class TestScalarFunctions:
    """Tests for scalar functions."""

    def test_abs_positive(self):
        """Test absolute value of positive number."""
        result = scalar_abs(Number(5, None))
        
        assert isinstance(result, Number)
        assert result.number == 5.0

    def test_abs_negative(self):
        """Test absolute value of negative number."""
        result = scalar_abs(Number(-5, None))
        
        assert result.number == 5.0

    def test_abs_wrong_argument_count(self):
        """Test abs with wrong number of arguments."""
        with pytest.raises(ValueError, match="requires exactly 1 argument"):
            scalar_abs(Number(1, None), Number(2, None))

    def test_round_no_decimals(self):
        """Test rounding to nearest integer."""
        result = scalar_round(Number(3.7, None))
        
        assert isinstance(result, Number)
        assert result.number == 4.0

    def test_round_with_decimals(self):
        """Test rounding to specified decimal places."""
        result = scalar_round(Number(3.14159, None), Number(2, None))
        
        assert result.number == 3.14

    def test_round_wrong_argument_count(self):
        """Test round with wrong number of arguments."""
        with pytest.raises(ValueError, match="requires 1 or 2 arguments"):
            scalar_round(Number(1, None), Number(2, None), Number(3, None))


class TestFunctionCallIntegration:
    """Integration tests for function calls with the registry."""

    def test_nested_function_calls(self):
        """Test nested function calls work correctly."""
        registry = FunctionRegistry()
        
        # Calculate sum(multiply([1, 2], [3, 4]))
        # multiply([1, 2], [3, 4]) = [3, 8]
        # sum([3, 8]) = 11
        multiply_call = FunctionCall(
            name="multiply",
            args=[
                [Number(1, None), Number(2, None)],
                [Number(3, None), Number(4, None)]
            ]
        )
        
        multiply_result = registry.execute(multiply_call)
        
        sum_call = FunctionCall(name="sum", args=[multiply_result])
        result = registry.execute(sum_call)
        
        assert isinstance(result, Number)
        assert result.number == 11.0

    def test_function_with_identifier_resolution(self):
        """Test function calls with identifier arguments."""
        registry = FunctionRegistry()
        
        # Create function call: sum(x, y, z)
        func_call = FunctionCall(
            name="sum",
            args=[
                Identifier("x"),
                Identifier("y"),
                Identifier("z")
            ]
        )
        
        # Execute with context
        result = registry.execute(
            func_call,
            x=Number(1, None),
            y=Number(2, None),
            z=Number(3, None)
        )
        
        assert isinstance(result, Number)
        assert result.number == 6.0

    def test_function_call_with_boolean_context(self):
        """Test function calls with boolean values."""
        registry = FunctionRegistry()
        
        func_call = FunctionCall(
            name="sum",
            args=[Boolean(True), Boolean(False), Boolean(True)]
        )
        
        result = registry.execute(func_call)
        
        # True + False + True = 1 + 0 + 1 = 2
        assert result.number == 2.0
