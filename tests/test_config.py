import pytest

from cadicalc.config import Config


def test_config_from_dict() -> None:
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


def test_config_from_toml() -> None:
    config = Config.from_toml("config.toml")
    assert config.DEFAULT_SAVE_PATH == "cadicalc/data"
    assert config.AUTOSAVE_INTERVAL == 300
    assert config.AUTOSAVE
    assert config.VERBOSE
    assert not config.DEBUG
    assert config.LOGGING
    assert config.LOG_PATH == "cadicalc/logs"
    assert config.LOG_LEVEL == "DEBUG"
    assert config.LOG_FILE == "cadicalc.log"
