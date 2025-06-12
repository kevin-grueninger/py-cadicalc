from .util import Validate

# Global registry for field validators
VALIDATORS = {}


def register_validator(field_name, validator):
    """Register a validator function for a field name."""
    VALIDATORS[field_name] = validator


def validate_field(field_name, value):
    """Validate a value for a given field name using the registered validator.

    Returns True if valid, or an error message if invalid (or False for legacy).
    """
    if isinstance(value, Validate):
        return value.is_valid()
    validator = VALIDATORS.get(field_name)
    if validator is None:
        return True  # No validation rule, accept by default
    return validator(value)
