import pytest
from hypothesis import given, settings
from hypothesis import strategies as st

from cadicalc import config


# Strategy for generating LoggingLevel
@st.composite
def logging_level_strategy(draw) -> config.LoggingLevel:
    return draw(st.sampled_from(list(config.LoggingLevel)))


@st.composite
def language_strategy(draw) -> config.Language:
    return draw(st.sampled_from(list(config.Language)))


@st.composite
def version_strategy(draw) -> str:
    major = draw(st.integers(min_value=0, max_value=10))
    minor = draw(st.integers(min_value=0, max_value=10))
    patch = draw(st.integers(min_value=0, max_value=10))
    return f"{major}.{minor}.{patch}"


# Strategy for generating Config objects
@st.composite
def config_strategy(draw) -> config.Config:
    return config.Config(
        version=draw(version_strategy()),
        default_save_path=draw(st.text(min_size=1)),
        autosave_interval=draw(st.integers(min_value=1)),
        autosave=draw(st.booleans()),
        verbose=draw(st.booleans()),
        debug=draw(st.booleans()),
        logging=draw(st.booleans()),
        log_path=draw(st.text(min_size=1)),
        log_level=draw(logging_level_strategy()),
        log_file=draw(st.text(min_size=1)),
        parameters_template=draw(st.one_of(st.none(), st.text(min_size=1))),
        language=draw(st.sampled_from(list(config.Language))),
    )


@given(config_strategy())
def test_config(config_instance):
    """Test Config class."""
    assert isinstance(config_instance, config.Config)
    assert isinstance(config_instance.version, str)
    assert isinstance(config_instance.default_save_path, str)
    assert isinstance(config_instance.autosave_interval, int)
    assert isinstance(config_instance.autosave, bool)
    assert isinstance(config_instance.verbose, bool)
    assert isinstance(config_instance.debug, bool)
    assert isinstance(config_instance.logging, bool)
    assert isinstance(config_instance.log_path, str)
    assert isinstance(config_instance.log_level, config.LoggingLevel)
    assert isinstance(config_instance.log_file, str)
    assert config_instance.parameters_template is None or isinstance(
        config_instance.parameters_template, str
    )
    assert isinstance(config_instance.language, config.Language)


@st.composite
def config_with_wrong_type_strategy(draw):
    # Create a valid config first
    valid_config = draw(config_strategy())

    # Define field types and their invalid values
    field_invalid_types = {
        "version": st.integers(min_value=0),  # should be string
        "default_save_path": st.integers(min_value=0),  # should be string
        "autosave_interval": st.text(),  # should be int
        "autosave": st.integers(min_value=0),  # should be bool
        "verbose": st.text(),  # should be bool
        "debug": st.text(),  # should be bool
        "logging": st.text(),  # should be bool
        "log_path": st.integers(min_value=0),  # should be string
        "log_level": st.text(),  # should be LoggingLevel
        "log_file": st.integers(min_value=0),  # should be string
        "language": st.integers(min_value=0),  # should be Language
    }

    # Select a random field to modify
    field = draw(st.sampled_from(list(field_invalid_types.keys())))
    # Generate an invalid value for that field
    invalid_value = draw(field_invalid_types[field])
    # Set the invalid value
    setattr(valid_config, field, invalid_value)
    return valid_config


@given(config_with_wrong_type_strategy())
def test_config_wrong_types(invalid_config):
    """Test Config class with invalid types."""
    with pytest.raises((TypeError, ValueError)):
        # Validate should fail when accessing invalid field
        config.Config.from_dict(invalid_config)
