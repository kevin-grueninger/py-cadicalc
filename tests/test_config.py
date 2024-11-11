"""Tests for the Config class."""

import os


def test_config_from_dict() -> None:
    """Test creating a Config object from a dictionary."""
    from cadicalc.config import Config

    data = {
        "DEFAULT_SAVE_PATH": "my_save_path",
        "AUTOSAVE_INTERVAL": 300,
        "AUTOSAVE": False,
        "VERBOSE": True,
        "DEBUG": False,
        "LOGGING": True,
        "LOG_PATH": "my_log_path",
        "LOG_LEVEL": "INFO",
        "LOG_FILE": "my_log_file.log",
        "PARAMETERS_TEMPLATE": None,
    }
    config = Config.from_dict(data)
    assert config.default_save_path == "my_save_path"
    assert config.autosave_interval == 300
    assert not config.autosave
    assert config.verbose
    assert not config.debug
    assert config.logging
    assert config.log_path == "my_log_path"
    assert config.log_level == "INFO"
    assert config.log_file == "my_log_file.log"
    assert config.parameters_template is None


def test_config_from_toml() -> None:
    """Test creating a Config object from a TOML file."""
    from cadicalc.config import Config

    # create a dummy config.toml file
    config_file = "test_dummy_config.toml"
    try:
        with open(config_file, "w", encoding="utf-8") as f:
            f.write(
                """
                DEFAULT_SAVE_PATH = "cadicalc/data"
                AUTOSAVE_INTERVAL = 300
                AUTOSAVE = true
                VERBOSE = true
                DEBUG = false
                LOGGING = true
                LOG_PATH = "cadicalc/logs"
                LOG_LEVEL = "DEBUG"
                LOG_FILE = "cadicalc.log"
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
        assert config.log_level == "DEBUG"
        assert config.log_file == "cadicalc.log"
        assert config.parameters_template is None
    except Exception as e:
        raise e
    finally:
        # remove the dummy config.toml file
        if config_file and os.path.exists(config_file):
            os.remove(config_file)
