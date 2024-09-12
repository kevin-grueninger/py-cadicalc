"""Main entry point for the cadicalc package.

This module is the main entry point for the cadicalc package. It is responsible
for parsing command line arguments, reading the configuration file, and running
the main application.
"""

import argparse
import logging
import os
import tomllib

from cadicalc.config import Config, read_config
from cadicalc.main import run_cadicalc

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

    config: Config | None = None

    try:
        if args.config:
            config = read_config(args.config)
        else:
            # check for default config file location
            if os.path.exists("config.toml"):
                config = read_config("config.toml")
            else:  # create the default config
                logging.debug("No config file found, creating default config.")
                config = Config()

    except tomllib.TOMLDecodeError as e:
        logging.error("Error reading config file: %s", e)
        exit(1)
    run_cadicalc(config)
