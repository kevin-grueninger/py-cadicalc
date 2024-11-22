import cadicalc.config
import cadicalc.gui.log as log
import logging
from _typeshed import Incomplete
from typing import Never

class ListHandler(logging.Handler):
    """Custom logging handler that stores log records in a list."""

    log_list: Incomplete
    log_model: Incomplete
    def __init__(self, log_list: list[str], log_model: log.LogModel) -> None: ...
    def emit(self, record: logging.LogRecord) -> None:
        """Store the log record in the list and notify the model."""

def run_cadicalc(config: cadicalc.config.Config) -> Never:
    """Run the cadicalc application."""
