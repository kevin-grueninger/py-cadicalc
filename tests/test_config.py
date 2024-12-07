"""Tests for the Config class."""

import os
from tempfile import gettempdir
from unittest.mock import mock_open, patch
from uuid import uuid4

import cadicalc
from cadicalc import config
from cadicalc.config import Config
from cadicalc.translate import Language


def test_config_from_dict() -> None:
    """Test creating a Config object from a dictionary."""
    data = {
        "default_save_path": "my_save_path",
        "autosave_interval": 300,
        "autosave": False,
        "verbose": True,
        "debug": False,
        "logging": True,
        "log_path": "my_log_path",
        "log_level": "INFO",
        "log_file": "my_log_file.log",
        "parameters_template": None,
        "language": "en-gb",
    }
    config = cadicalc.config.Config.from_dict(data)
    assert config.default_save_path == "my_save_path"
    assert config.autosave_interval == 300
    assert not config.autosave
    assert config.verbose
    assert not config.debug
    assert config.logging
    assert config.log_path == "my_log_path"
    assert config.log_level == cadicalc.config.LoggingLevel.INFO
    assert config.log_file == "my_log_file.log"
    assert config.parameters_template is None
    assert config.language == Language.English


def test_config_from_toml() -> None:
    """Test creating a Config object from a TOML file."""
    from cadicalc.config import Config

    # create a dummy config.toml file
    config_file = "test_dummy_config.toml"
    try:
        with open(config_file, "w", encoding="utf-8") as f:
            f.write(
                """
                default_save_path = "cadicalc/data"
                autosave_interval = 300
                autosave = true
                verbose = true
                debug = false
                logging = true
                log_path = "cadicalc/logs"
                log_level = "DEBUG"
                log_file = "cadicalc.log"
                # parameters_template = None,
                language = "en-gb"
                """
            )

        config = Config.from_toml(config_file)
        assert isinstance(config, Config)

        assert config.default_save_path == "cadicalc/data"
        assert config.autosave_interval == 300
        assert config.autosave
        assert config.verbose
        assert not config.debug
        assert config.logging
        assert config.log_path == "cadicalc/logs"
        assert config.log_level == cadicalc.config.LoggingLevel.DEBUG
        assert config.log_file == "cadicalc.log"
        assert config.parameters_template is None
        assert config.language == Language.English

    except Exception as e:
        raise e
    finally:
        # remove the dummy config.toml file
        if config_file and os.path.exists(config_file):
            os.remove(config_file)


def test_from_dict() -> None:
    """Test creating a Config object from a dictionary."""
    data = {
        "default_save_path": "my_save_path",
        "autosave_interval": 300,
        "autosave": False,
        "verbose": True,
        "debug": False,
        "logging": True,
        "log_path": "my_log_path",
        "log_level": "INFO",
        "log_file": "my_log_file.log",
        "parameters_template": None,
        "language": "en-gb",
    }
    config = cadicalc.config.Config.from_dict(data)
    assert config.default_save_path == "my_save_path"
    assert config.autosave_interval == 300
    assert not config.autosave
    assert config.verbose
    assert not config.debug
    assert config.logging
    assert config.log_path == "my_log_path"
    assert config.log_level == cadicalc.config.LoggingLevel.INFO
    assert config.log_file == "my_log_file.log"
    assert config.parameters_template is None
    assert config.language == Language.English


def test_from_toml() -> None:
    """Test creating a Config object from a TOML file."""
    # create a dummy config.toml file
    config_file = os.path.join(gettempdir(), f"{uuid4()}_test_dummy_config.toml.toml")
    try:
        with open(config_file, "w", encoding="utf-8") as f:
            f.write(
                """
                default_save_path = "cadicalc/data"
                autosave_interval = 300
                autosave = true
                verbose = true
                debug = false
                logging = true
                log_path = "cadicalc/logs"
                log_level = "DEBUG"
                log_file = "cadicalc.log"
                language = "de-de"
                """
            )

        config = Config.from_toml(config_file)
        assert isinstance(config, Config)

        assert config.default_save_path == "cadicalc/data"
        assert config.autosave_interval == 300
        assert config.autosave
        assert config.verbose
        assert not config.debug
        assert config.logging
        assert config.log_path == "cadicalc/logs"
        assert config.log_level == cadicalc.config.LoggingLevel.DEBUG
        assert config.log_file == "cadicalc.log"
        assert config.parameters_template is None
        assert config.language == Language.German
    except Exception as e:
        raise e
    finally:
        # remove the dummy config.toml file
        if config_file and os.path.exists(config_file):
            os.remove(config_file)


def test_from_toml_oserror() -> None:
    """Test handling of OSError in from_toml method."""
    # Create non-existent file path
    tmp_path = gettempdir()
    bad_file = os.path.join(tmp_path, "non_existent_config.toml")

    # Mock open to raise OSError
    mock = mock_open()
    mock.side_effect = OSError("Mock OSError")

    with patch("builtins.open", mock):
        try:
            _ = Config.from_toml(bad_file)
        except Exception as e:
            assert isinstance(e, OSError)
            assert str(e) == "Mock OSError"


def test_mock_os_error() -> None:
    """Test handling of OSError in from_toml method."""
    # Create non-existent file path
    tmp_path = gettempdir()
    bad_file = os.path.join(tmp_path, "non_existent_config.toml")

    # Mock open to raise OSError
    mock = mock_open()
    mock.side_effect = OSError("Mock OSError")

    with patch("builtins.open", mock):
        try:
            _ = config.read_config(bad_file)
        except Exception as e:
            assert isinstance(e, OSError)
            assert str(e) == "Mock OSError"
