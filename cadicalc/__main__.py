"""Main entry point for the cadicalc package.

This module is the main entry point for the cadicalc package. It is responsible
for parsing command line arguments, reading the configuration file, and running
the main application.
"""

import argparse
import logging
import tomllib

from cadicalc.config import Config, read_config
from cadicalc.main import run_cadicalc


def ensure_config(config: tomllib.TOMLDecodeError | OSError | Config) -> Config:
    """Check the config file and ensure a valid Config object is returned."""
    if isinstance(config, Config):
        return config
    if isinstance(config, tomllib.TOMLDecodeError):
        logging.error("Error reading config file: %s", config)
        exit(1)
    if isinstance(config, OSError):
        logging.error("No config file found, creating default config")
        return Config()
    logging.error("Invalid config file")
    exit(1)


if __name__ == "__main__":
    # set up logging
    logging.basicConfig(level=logging.DEBUG)

    logger = logging.getLogger()
    logger.setLevel(logging.DEBUG)
    # set logger format
    formatter = logging.Formatter("[%(asctime)s][%(levelname)s] %(message)s")
    for handler in logger.handlers:
        handler.setFormatter(formatter)

    # parse arguments and figure out whether to read the config
    # from a default location or from a file specified by the user

    parser = argparse.ArgumentParser(description="Calculate CADIs")
    parser.add_argument("--config", type=str, help="Path to the configuration file")
    args = parser.parse_args()

    config: Config

    # create config
    conf_file: str = args.config or "config.toml"
    config = ensure_config(read_config(conf_file))

    # setup logging level
    logger.setLevel(config.LOG_LEVEL)

    run_cadicalc(config)
