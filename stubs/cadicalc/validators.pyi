from _typeshed import Incomplete

from .util import Validate as Validate

VALIDATORS: Incomplete

def register_validator(field_name, validator) -> None:
    """Register a validator function for a field name."""

def validate_field(field_name, value):
    """Validate a value for a given field name using the registered validator.

    Returns True if valid, or an error message if invalid (or False for legacy).
    """
