from enum import Enum
from typing import Callable

from _typeshed import Incomplete
from PySide6.QtGui import QAction
from PySide6.QtWidgets import QWidget

from cadicalc.gui.file import FileWindow as FileWindow
from cadicalc.gui.table import TableModel as TableModel

class ComponentKey(Enum):
    """
    The keys for the resource manager
    """

    MAIN: Incomplete
    TOPBAR: Incomplete
    FILE: Incomplete
    TABLE: Incomplete

class TopbarBridge(QWidget):
    """
    The programs header containing the menu bar and status displays
    """

    menu_bar: Incomplete
    file_button: Incomplete
    main_layout: Incomplete
    def __init__(self, parent: QWidget | None) -> None: ...
    def file_button_pressed(self, action: QAction) -> None: ...
    file_window: Incomplete
    def open_fd(self) -> None: ...
    def topbarModel(self) -> Callable[[], None]: ...
