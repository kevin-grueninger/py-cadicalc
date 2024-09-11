import logging
import os
import sys
from enum import Enum
from pathlib import Path

from cadicalc.resource import ResourceManager

sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), "..")))

from PySide6.QtCore import Property, QObject, Slot

# package root dir of cadicalc
_GUI_RESOURCE_ROOT = (
    Path(sys.modules["cadicalc"].__file__).parent / ".." / "resources" / "gui"
)


# resource manager keys
class ComponentKey(Enum):
    """
    The keys for the resource manager
    """

    MAIN = (_GUI_RESOURCE_ROOT / "Main.qml").as_posix()
    TOPBAR = (_GUI_RESOURCE_ROOT / "Topbar.qml").as_posix()
    FILE = (_GUI_RESOURCE_ROOT / "File.qml").as_posix()
    TABLE = (_GUI_RESOURCE_ROOT / "Table.qml").as_posix()


class MainBridge(QObject):
    """
    The main window of the program
    """

    @Slot()
    def open_file_dialog(self) -> None:
        logging.debug("Open file dialog")
        pass

    @Slot()
    def save_file(self) -> None:
        logging.debug("Save file")
        pass

    @Slot()
    def load_file(self) -> None:
        logging.debug("Load file")
        pass

    @Slot()
    def create_file(self) -> None:
        logging.debug("Create file")
        pass

    @Slot()
    def close_file(self) -> None:
        logging.debug("Close file")
        pass

    @Slot()
    def print_file(self) -> None:
        logging.debug("Print file")
        pass

    @Slot()
    def exit(self) -> None:
        logging.debug("Exit")
        pass


class TopbarBridge(QObject):
    """
    The programs header containing the menu bar and status displays
    """

    @Slot()
    def open_profile(self) -> None:
        logging.debug("Open profile")
        ResourceManager.instance().get_resource("data/patientDataModel").add_row(
            "Name", "Value"
        )
        pass


class TableRowBridge(QObject):
    """
    The bridge for the table row containing the patient's test data
    """

    @Property(str)
    def name() -> str:
        return "Name"

    @Property(str)
    def value() -> str:
        return "Value"
