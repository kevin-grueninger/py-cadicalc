import logging
import os
import sys
from enum import Enum
from pathlib import Path

sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), "..")))

from PySide6 import QtWidgets
from PySide6.QtCore import Property, QObject, Slot
from PySide6.QtWidgets import (
    QHBoxLayout,
    QPushButton,
    QSizePolicy,
    QTableView,
    QWidget,
)

from cadicalc.gui.file import FileWindow
from cadicalc.gui.table import TableModel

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


if __name__ == "__main__":

    class Widget(QWidget):
        def open_fd(self) -> None:
            self.file_window = FileWindow()
            self.file_window.show()

        def __init__(self) -> None:
            QWidget.__init__(self)
            self.table = QTableView()

            data = [
                [4, 9, 2],
                [1, 0, 0],
                [3, 5, 0],
                [3, 3, 2],
                [7, 8, 9],
            ]

            self.model = TableModel(
                data,
                header=["a", "b", "c"],
            )
            self.table.setModel(self.model)

            self.button = QPushButton("Open")
            self.button.clicked.connect(self.open_fd)
            self.main_layout = QHBoxLayout()
            size = QSizePolicy(QSizePolicy.Preferred, QSizePolicy.Preferred)  # type: ignore
            size.setHorizontalStretch(4)

            self.table.setSizePolicy(size)
            self.main_layout.addWidget(self.table)

            self.button.setSizePolicy(size)
            self.main_layout.addWidget(self.button)

            self.setLayout(self.main_layout)
            geometry = self.screen().availableGeometry()
            self.setFixedSize(geometry.width() * 0.8, geometry.height() * 0.7)  # type: ignore

    class MainWindow(QtWidgets.QMainWindow):
        def __init__(self) -> None:
            super().__init__()

            # self.setCentralWidget(self.table)
            self.widget = Widget()
            self.setCentralWidget(self.widget)

    app = QtWidgets.QApplication(sys.argv)
    window = MainWindow()
    window.show()
    app.exec()
