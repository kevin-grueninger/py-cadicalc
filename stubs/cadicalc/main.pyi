from cadicalc.config import Config as Config
from cadicalc.gui.gui import MainBridge as MainBridge, TableRowBridge as TableRowBridge, TopbarBridge as TopbarBridge
from cadicalc.gui.table import PatientDataModel as PatientDataModel
from cadicalc.resource import ResourceManager as ResourceManager
from typing import Never

def run_cadicalc(config: Config) -> Never:
    """Run the cadicalc application."""
