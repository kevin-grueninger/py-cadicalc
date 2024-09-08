import argparse

from cadicalc.config import Config, read_config
from cadicalc.main import run_cadicalc

if __name__ == "__main__":
    # parse arguments and figure out whether to read the config
    # from a default location or from a file specified by the user

    parser = argparse.ArgumentParser(description="Calculate CADIs")
    parser.add_argument("--config", type=str, help="Path to the configuration file")
    args = parser.parse_args()

    config: Config | None = None

    if args.config:
        config = read_config(args.config)
    else:
        config = read_config("config.toml")

    run_cadicalc(config)
