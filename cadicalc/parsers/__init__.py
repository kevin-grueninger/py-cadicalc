"""Module for text parsers and utilities."""

from . import parser_definitions, rules

RuleFunction = parser_definitions.RuleFunction
PackedRuleFunction = parser_definitions.PackedRuleFunction

__all__ = ["PackedRuleFunction", "RuleFunction", "rules"]
