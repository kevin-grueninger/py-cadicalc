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
from .config import Config, locate_config, read_config
from .translate import translate_by_key


def run_cadicalc() -> None:
    """Run the cadicalc application."""
    app = App(bridges=create_gui_bridges())
    app.load(str(resource.ResourceManager.instance()["gui/main"]))

    # if the patient data is already loaded, load it into the patient data model
    if (patient := resource.ResourceManager.instance()["data/patient"]) is not None:
        app.bridge("patientDataModel").load_patient(patient)  # type: ignore

    app.register_qml_types(gui.ScoreBridge, "Score")
    app.register_qml_types(graph.BarGraphItem, "BarGraph")

    if not app.engine.rootObjects():
        sys.exit(-1)
    exit_code = app.app.exec()
    if exit_code == 0:
        logging.info("Application exited successfully.")
    else:
        logging.error("Application exited with error code %d", exit_code)

    # clean up resources and shutdown

    sys.exit(exit_code)


def ensure_config(
    config_path: str | None,
) -> Config:
    """Check the config file and ensure a valid Config object is returned."""
    if isinstance(config_path, str):
        try:
            return read_config(config_path)
        except (tomlkit.exceptions.TOMLKitError, OSError) as error:
            logging.error("Error reading config file: %s", error)
            # return default config
    logging.info("No config file found, using default config.")
    config = Config()
    file.save_config(config, None)  # use default path
    return config


def parse_args() -> argparse.Namespace:
    """Handle command line arguments."""
    parser = argparse.ArgumentParser(
        prog="cadicalc",
        description=translate_by_key("m_cadicalc_description"),
    )
    parser.add_argument(
        "--config",
        type=str,
        help=translate_by_key("m_config_file_help"),
    )
    parser.add_argument(
        "--debug",
        action="store_true",
        help=translate_by_key("m_debug_mode_help"),
    )
    parser.add_argument(
        "--log-file",
        type=str,
        default=translate_by_key("m_default_log_file"),
        help=translate_by_key("m_log_file_help"),
    )
    parser.add_argument(
        "--log-level",
        type=str,
        help=translate_by_key("m_log_level_help"),
        choices=[
            "debug",
            "DEBUG",
            "info",
            "INFO",
            "warning",
            "WARNING",
            "error",
            "ERROR",
            "critical",
            "CRITICAL",
        ],
    )

    # the last argument is the patient file
    parser.add_argument(
        "patient_file",
        type=str,
        nargs="?",
        help=translate_by_key("m_patient_file_help"),
    )

    args = parser.parse_args()
    if args.debug:
        logging.basicConfig(level=logging.DEBUG)
    else:
        logging.basicConfig(level=logging.INFO)

    return args


def main() -> None:
    """Main entry point for cadicalc."""
    args = parse_args()

    # set up logging

    logging.basicConfig(
        filename=args.log_file,
        # TODO set to INFO in production
        level=args.log_level if args.log_level else logging.DEBUG,
    )
    logger = logging.getLogger()

    # set logger format
    # if we are in debug mode, we want to see the filename and line number
    if logger.level == logging.DEBUG:
        formatter = logging.Formatter(
            "[%(asctime)s][%(levelname)s][%(filename)s:%(lineno)d] %(message)s"
        )
    else:  # otherwise, we just want the message
        formatter = logging.Formatter("[%(asctime)s][%(levelname)s] %(message)s")
    for handler in logger.handlers:
        handler.setFormatter(formatter)

    if args.patient_file:
        patient = file.import_patient_data(args.patient_file)
        if patient is None:
            logging.warning(translate_by_key("m_failed_load_patient"))
            return
        if isinstance(patient, OSError):
            logging.error(translate_by_key("m_failed_load_patient_error").format(error=patient))
            return
        resource.ResourceManager.instance().add_resource("data/patient", resource.Resource(patient))

    # Check and load the config file
    conf_path: str = args.config
    if conf_path is None:
        # try to locate config file
        conf_path = locate_config()
    config = ensure_config(conf_path)

    # setup logging level
    logger.setLevel(config.log_level.value)  # type: ignore

    with resource.ResourceManager.instance() as manager:
        # Register config
        manager.add_resource("config", resource.Resource(config))

        # Register GUI resources
        manager.add_resource("gui/main", "resources/gui/Main.qml")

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

        # load external resources
        # file.load_external_scores()  # replaced by background loading
        # TODO: fix horrible performance of the parser before re-enabling this
        # file.load_external_scores_background()

        # Register Validators
        file.load_rules()
        file.load_rule_text()
    logging.info("Starting cadicalc")
    run_cadicalc()  # type: ignore


if __name__ == "__main__":
    main()
