"""Main entry point for the cadicalc package.

This module is the main entry point for the cadicalc package. It is responsible
for parsing command line arguments, reading the configuration file, and running
the main application.
"""

import argparse
import logging
import tomllib

import cadicalc.config as cad_config
import cadicalc.main as cad_main


def ensure_config(
    config: tomllib.TOMLDecodeError | OSError | cad_config.Config,
) -> cad_config.Config:
    """Check the config file and ensure a valid Config object is returned."""
    if isinstance(config, cad_config.Config):
        return config
    if isinstance(config, tomllib.TOMLDecodeError):
        logging.error("Error reading config file: %s", config)
        exit(1)
    if isinstance(config, OSError):
        logging.error("No config file found, creating default config")
        return cad_config.Config()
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

    config: cad_config.Config

    # create config
    conf_file: str = args.config or "config.toml"
    config = ensure_config(cad_config.read_config(conf_file))

    # setup logging level
    logger.setLevel(config.log_level)

    cad_main.run_cadicalc(config)
