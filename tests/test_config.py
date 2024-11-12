"""Tests for the Config class."""

import os

import cadicalc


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
    }
    config = cadicalc.config.Config.from_dict(data)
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
                default_save_path = "cadicalc/data"
                autosave_interval = 300
                autosave = true
                verbose = true
                debug = false
                logging = true
                log_path = "cadicalc/logs"
                log_level = "DEBUG"
                log_file = "cadicalc.log"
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
