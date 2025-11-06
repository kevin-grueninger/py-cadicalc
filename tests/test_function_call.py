"""Tests for function call parsing in the rules system."""

import pytest

from cadicalc.parsers.parser_definitions import (
    Boolean,
    Expression,
    FunctionCall,
    Identifier,
    Number,
    evaluate_expression,
)
from cadicalc.parsers.rules import (
    expression,
    function_call,
    rule,
    rules,
)


class TestFunctionCallParsing:
    """Test parsing of function calls."""

    def test_function_call_no_args(self):
        """Test parsing a function call with no arguments."""
        result = function_call.parse_string("func()")[0]
        assert isinstance(result, FunctionCall)
        assert result.name == "func"
        assert result.args == []

    def test_function_call_one_arg(self):
        """Test parsing a function call with one argument."""
        result = function_call.parse_string("func(x)")[0]
        assert isinstance(result, FunctionCall)
        assert result.name == "func"
        assert len(result.args) == 1
        # The arg should be an Expression wrapping an Identifier
        assert isinstance(result.args[0], Expression)
        assert isinstance(result.args[0].a, Identifier)
        assert result.args[0].a.ident == "x"

    def test_function_call_multiple_args(self):
        """Test parsing a function call with multiple arguments."""
        result = function_call.parse_string("func(x, y, z)")[0]
        assert isinstance(result, FunctionCall)
        assert result.name == "func"
        assert len(result.args) == 3

    def test_function_call_with_numbers(self):
        """Test parsing a function call with numeric arguments."""
        result = function_call.parse_string("func(1, 2, 3)")[0]
        assert isinstance(result, FunctionCall)
        assert result.name == "func"
        assert len(result.args) == 3
        # Each arg should be an Expression wrapping a Number
        for arg in result.args:
            assert isinstance(arg, Expression)
            assert isinstance(arg.a, Number)

    def test_function_call_with_expressions(self):
        """Test parsing a function call with expression arguments."""
        result = function_call.parse_string("func(x + 1, y * 2)")[0]
        assert isinstance(result, FunctionCall)
        assert result.name == "func"
        assert len(result.args) == 2
        # Each arg should be an expression
        assert isinstance(result.args[0], Expression)
        assert result.args[0].op == "+"
        assert isinstance(result.args[1], Expression)
        assert result.args[1].op == "*"

    def test_function_call_nested(self):
        """Test parsing nested function calls."""
        result = function_call.parse_string("outer(inner(x))")[0]
        assert isinstance(result, FunctionCall)
        assert result.name == "outer"
        assert len(result.args) == 1
        # The arg should be an Expression wrapping a FunctionCall
        assert isinstance(result.args[0], Expression)
        inner = result.args[0].a
        assert isinstance(inner, FunctionCall)
        assert inner.name == "inner"

    def test_function_call_with_whitespace(self):
        """Test parsing function calls with various whitespace."""
        test_cases = [
            "func( x )",
            "func(  x  ,  y  )",
            "func(\n  x,\n  y\n)",
        ]
        for test_str in test_cases:
            result = function_call.parse_string(test_str)[0]
            assert isinstance(result, FunctionCall)
            assert result.name == "func"


class TestFunctionCallInExpressions:
    """Test function calls within larger expressions."""

    def test_function_call_in_expression(self):
        """Test parsing a function call within an arithmetic expression."""
        result = expression.parse_string("a + func(x) + b")[0]
        assert isinstance(result, Expression)
        # The expression tree should have function call somewhere
        assert result.op in ["+", None]

    def test_function_call_as_sole_expression(self):
        """Test function call as the only element in an expression."""
        result = expression.parse_string("func(x, y)")[0]
        assert isinstance(result, Expression)
        assert isinstance(result.a, FunctionCall)
        assert result.a.name == "func"

    def test_function_call_in_comparison(self):
        """Test function call in a comparison expression."""
        result = expression.parse_string("func(x) > 10")[0]
        assert isinstance(result, Expression)
        assert result.op == ">"

    def test_function_call_in_logical_expression(self):
        """Test function call in a logical expression."""
        result = expression.parse_string("func(x) and func(y)")[0]
        assert isinstance(result, Expression)
        assert result.op == "and"


class TestFunctionCallInRules:
    """Test function calls within rule definitions."""

    def test_simple_rule_with_function(self):
        """Test a simple rule containing a function call."""
        result = rule.parse_string("my_rule: func(x)")[0]
        assert result.ident.ident == "my_rule"
        assert isinstance(result.expr, Expression)
        assert isinstance(result.expr.a, FunctionCall)

    def test_rule_with_function_in_expression(self):
        """Test a rule with function call in a larger expression."""
        result = rule.parse_string("my_rule: func(x) + 10")[0]
        assert result.ident.ident == "my_rule"
        assert isinstance(result.expr, Expression)
        assert result.expr.op == "+"

    def test_multiple_rules_with_functions(self):
        """Test parsing multiple rules containing function calls."""
        test_str = """
        rule1: func1(x)
        rule2: func2(y, z)
        rule3: a + func3(b)
        """
        result = rules.parse_string(test_str).as_list()
        assert len(result) == 3
        assert all(hasattr(r, "ident") for r in result)


class TestFunctionCallNegativeCases:
    """Test cases that should fail or parse differently."""

    def test_identifier_without_parens_not_function(self):
        """Test that identifier without parentheses is not parsed as function call."""
        # This should parse as an identifier, not a function call
        result = expression.parse_string("func")[0]
        assert isinstance(result, Expression)
        assert isinstance(result.a, Identifier)
        assert result.a.ident == "func"
        # Should NOT be a FunctionCall
        assert not isinstance(result.a, FunctionCall)

    def test_missing_closing_paren(self):
        """Test that missing closing parenthesis causes error."""
        with pytest.raises(Exception):  # pyparsing.ParseException
            function_call.parse_string("func(x")

    def test_missing_opening_paren(self):
        """Test that missing opening parenthesis parses as identifier."""
        # This should not parse as a function call
        result = expression.parse_string("func x)")[0]
        # Should parse "func" as identifier, "x)" will cause issues
        # or parse error depending on context

    def test_empty_string_not_function(self):
        """Test that empty string doesn't parse."""
        with pytest.raises(Exception):
            function_call.parse_string("")


class TestFunctionCallEvaluation:
    """Test evaluation behavior of function calls."""

    def test_function_call_evaluation_preserves_structure(self):
        """Test that evaluating a function call preserves its structure."""
        func = FunctionCall(
            name="test_func",
            args=[Identifier("x"), Number(5, None)]
        )
        # Wrap in expression
        expr = Expression(a=func, op=None, b=None)
        
        # Evaluate with parameters
        result = evaluate_expression(expr, x=Number(10, None))
        
        # Should return a function call with evaluated arguments
        assert isinstance(result, FunctionCall)
        assert result.name == "test_func"
        # First arg should be resolved to Number(10)
        assert isinstance(result.args[0], Number)
        assert result.args[0].number == 10
        # Second arg should remain as Number(5)
        assert isinstance(result.args[1], Number)
        assert result.args[1].number == 5

    def test_function_call_with_unresolved_identifiers(self):
        """Test function call with identifiers that can't be resolved."""
        func = FunctionCall(
            name="test_func",
            args=[Identifier("x"), Identifier("y")]
        )
        expr = Expression(a=func, op=None, b=None)
        
        # Evaluate without providing y
        result = evaluate_expression(expr, x=Number(10, None))
        
        # Should still return the function call with partially resolved args
        assert isinstance(result, FunctionCall)
        # x should be resolved, y should remain as Identifier
        assert isinstance(result.args[0], Number)
        assert isinstance(result.args[1], Identifier)


class TestFunctionCallEdgeCases:
    """Test edge cases and special scenarios."""

    def test_function_name_with_underscores(self):
        """Test function names with underscores."""
        result = function_call.parse_string("my_func_name(x)")[0]
        assert isinstance(result, FunctionCall)
        assert result.name == "my_func_name"

    def test_function_name_with_numbers(self):
        """Test function names with numbers (but not starting with number)."""
        result = function_call.parse_string("func123(x)")[0]
        assert isinstance(result, FunctionCall)
        assert result.name == "func123"

    def test_function_call_with_boolean_args(self):
        """Test function call with boolean arguments."""
        result = function_call.parse_string("func(true, false)")[0]
        assert isinstance(result, FunctionCall)
        assert len(result.args) == 2

    def test_function_call_with_units(self):
        """Test function call with arguments that have units."""
        result = function_call.parse_string("func(5kg, 10m)")[0]
        assert isinstance(result, FunctionCall)
        assert len(result.args) == 2
        # Each argument should be wrapped in Expression
        for arg in result.args:
            assert isinstance(arg, Expression)
            assert isinstance(arg.a, Number)
            assert arg.a.unit is not None

    def test_complex_nested_function_calls(self):
        """Test complex nested function call scenarios."""
        result = function_call.parse_string("outer(inner1(x), inner2(y, z))")[0]
        assert isinstance(result, FunctionCall)
        assert result.name == "outer"
        assert len(result.args) == 2
        # Both args should be function calls
        assert isinstance(result.args[0].a, FunctionCall)
        assert isinstance(result.args[1].a, FunctionCall)

    def test_function_call_in_parenthesized_expression(self):
        """Test function call within parentheses."""
        result = expression.parse_string("(func(x)) + 5")[0]
        assert isinstance(result, Expression)
        assert result.op == "+"

    def test_function_call_with_complex_expression_args(self):
        """Test function call with complex expressions as arguments."""
        result = function_call.parse_string("func((x + y) * z, a / b)")[0]
        assert isinstance(result, FunctionCall)
        assert len(result.args) == 2
        # First arg should be multiplication expression
        assert result.args[0].op == "*"
        # Second arg should be division expression
        assert result.args[1].op == "/"


if __name__ == "__main__":
    pytest.main([__file__, "-v"])
