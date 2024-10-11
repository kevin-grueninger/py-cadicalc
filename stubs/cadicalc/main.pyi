import logging
from _typeshed import Incomplete
from cadicalc.config import Config as Config
from cadicalc.gui.gui import BcnBioBridge as BcnBioBridge, ChadsVascBridge as ChadsVascBridge, Smart2Bridge as Smart2Bridge, SmartBridge as SmartBridge
from cadicalc.gui.log import LogModel as LogModel
from typing import Never

class ListHandler(logging.Handler):
    """Custom logging handler that stores log records in a list."""
    log_list: Incomplete
    log_model: Incomplete
    def __init__(self, log_list: list[str], log_model: LogModel) -> None: ...
    def emit(self, record: logging.LogRecord) -> None:
        """Store the log record in the list and notify the model."""

def run_cadicalc(config: Config) -> Never:
    """Run the cadicalc application."""
