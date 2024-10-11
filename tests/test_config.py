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
    assert config.DEFAULT_SAVE_PATH == "my_save_path"
    assert config.AUTOSAVE_INTERVAL == 300
    assert not config.AUTOSAVE
    assert config.VERBOSE
    assert not config.DEBUG
    assert config.LOGGING
    assert config.LOG_PATH == "my_log_path"
    assert config.LOG_LEVEL == "INFO"
    assert config.LOG_FILE == "my_log_file.log"
    assert config.PARAMETERS_TEMPLATE is None


def test_config_from_toml() -> None:
    """Test creating a Config object from a TOML file."""
    from cadicalc.config import Config

    try:
        # create a dummy config.toml file
        config_file = "test_dummy_config.toml"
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
        assert config.DEFAULT_SAVE_PATH == "cadicalc/data"
        assert config.AUTOSAVE_INTERVAL == 300
        assert config.AUTOSAVE
        assert config.VERBOSE
        assert not config.DEBUG
        assert config.LOGGING
        assert config.LOG_PATH == "cadicalc/logs"
        assert config.LOG_LEVEL == "DEBUG"
        assert config.LOG_FILE == "cadicalc.log"
        assert config.PARAMETERS_TEMPLATE is None
    except Exception as e:
        raise e
    finally:
        # remove the dummy config.toml file
        if os.path.exists(config_file):
            os.remove(config_file)
