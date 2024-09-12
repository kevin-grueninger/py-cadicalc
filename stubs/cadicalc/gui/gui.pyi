from PySide6.QtCore import QObject
from _typeshed import Incomplete
from cadicalc.resource import ResourceManager as ResourceManager
from enum import Enum

class ComponentKey(Enum):
    """
    The keys for the resource manager
    """
    MAIN: Incomplete
    TOPBAR: Incomplete
    FILE: Incomplete
    TABLE: Incomplete

class MainBridge(QObject):
    """
    The main window of the program
    """
    def open_file_dialog(self) -> None: ...
    def save_file(self) -> None: ...
    def load_file(self) -> None: ...
    def create_file(self) -> None: ...
    def close_file(self) -> None: ...
    def print_file(self) -> None: ...
    def exit(self) -> None: ...

class TopbarBridge(QObject):
    """
    The programs header containing the menu bar and status displays
    """
    def open_profile(self) -> None: ...

class TableRowBridge(QObject):
    """
    The bridge for the table row containing the patient's test data
    """
    def name(self) -> str: ...
    def value(self) -> str: ...
