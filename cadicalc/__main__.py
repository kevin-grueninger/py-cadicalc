"""Main entry point for the cadicalc package.

This module is the main entry point for the cadicalc package. It is responsible
for parsing command line arguments, reading the configuration file, and running
the main application.
"""

import argparse
import logging
import sys

import tomlkit
import tomlkit.exceptions
import ujson

from . import file, graph, gui, resource
from .app import App, create_gui_bridges
from .config import Config, read_config


def run_cadicalc() -> None:
    """Run the cadicalc application."""
    app = App(bridges=create_gui_bridges())
    app.load(str(resource.ResourceManager.instance()["gui/main"]))
    # bridges["tableModel"].load(rm["data/clinical_data"])  # type: ignore

    app.register_qml_types(gui.ScoreBridge, "Score")
    app.register_qml_types(graph.BarGraphItem, "BarGraph")

    if not app.engine.rootObjects():
        sys.exit(-1)
    sys.exit(app.app.exec())


def ensure_config(
    loaded_config: tomlkit.exceptions.TOMLKitError | OSError | Config,
) -> Config:
    """Check the config file and ensure a valid Config object is returned."""
    if isinstance(loaded_config, Config):
        return loaded_config
    if isinstance(loaded_config, tomlkit.exceptions.TOMLKitError):
        logging.error("Error reading config file: %s", loaded_config)
        sys.exit(1)
    if isinstance(loaded_config, OSError):
        logging.error("No config file found, creating default config")
        config = Config()
        file.save_config(config, None)  # use default path
        return config
    logging.error("Invalid config file")
    sys.exit(1)


def main() -> None:
    """Main entry point for cadicalc."""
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

    # create config
    conf_file: str = args.config or "config.toml"
    try:
        config = read_config(conf_file)
    except (tomlkit.exceptions.TOMLKitError, OSError) as error:
        config = ensure_config(error)

    # setup logging level
    logger.setLevel(config.log_level.value)  # type: ignore

    with resource.ResourceManager.instance() as manager:
        # Register config
        manager.add_resource("config", resource.Resource(config))

        # Register GUI resources
        manager.add_resource("gui/main", "resources/gui/Main.qml")
        manager.add_resource("gui/topbar", "resources/gui/Topbar.qml")

        manager.add_later(
            "data/text/display",
            resource.Then(lambda: "resources/data/display.json")
            .then(resource.later_load_file)
            .then(ujson.loads),
        )
        manager.add_later(
            "data/clinical_data",
            resource.Then(lambda: "resources/data/clinical_data.json")
            .then(resource.later_load_file)
            .then(ujson.loads),
        )

        # Register Validators
        file.load_rules()
        file.load_rule_text()
    logging.info("Starting cadicalc")
    run_cadicalc()  # type: ignore


if __name__ == "__main__":
    main()
