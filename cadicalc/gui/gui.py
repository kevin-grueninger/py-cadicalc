from enum import Enum
import os
from pathlib import Path
import sys
from typing import Callable

from cadicalc.resource import ResourceManager

sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), "..")))

from PySide6 import QtWidgets
from PySide6.QtCore import Property, QObject
from PySide6.QtGui import QAction
from PySide6.QtQml import QmlElement
from PySide6.QtWidgets import (
    QHBoxLayout,
    QMenu,
    QMenuBar,
    QPushButton,
    QSizePolicy,
    QTableView,
    QWidget,
)

from cadicalc.gui.file import FileWindow
from cadicalc.gui.table import TableModel


# package root dir of cadicalc
_GUI_RESOURCE_ROOT = Path(sys.modules["cadicalc"].__file__).parent / ".." / "resources" / "gui"


# resource manager keys
class ComponentKey(Enum):
    """
    The keys for the resource manager
    """

    MAIN: str = (_GUI_RESOURCE_ROOT / "Main.qml").as_posix()
    TOPBAR: str = (_GUI_RESOURCE_ROOT / "TopBar.qml").as_posix()
    FILE: str = (_GUI_RESOURCE_ROOT / "File.qml").as_posix()
    TABLE: str = (_GUI_RESOURCE_ROOT / "Table.qml").as_posix()




class TopbarBridge(QWidget):
    """
    The programs header containing the menu bar and status displays
    """

    def __init__(self, parent: QWidget | None) -> None:
        super().__init__(parent)
        self.menu_bar = QMenuBar()
        self.menu_bar.addMenu("ABCD")
        self.file_button = QMenu("File", self.menu_bar)
        self.file_button.triggered.connect(self.file_button_pressed)
        self.main_layout = QHBoxLayout()
        size = QSizePolicy(
            QSizePolicy.Policy.Expanding,
            QSizePolicy.Policy.Fixed,
        )
        self.setSizePolicy(size)

    def file_button_pressed(self, action: QAction) -> None:
        if action.text() == "Open":
            self.open_fd()

    def open_fd(self) -> None:
        self.file_window = FileWindow()
        self.file_window.show()

    @Property(QObject, constant=True)
    def topbarModel(self) -> Callable[[], None]:
        return self.topbarModel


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
