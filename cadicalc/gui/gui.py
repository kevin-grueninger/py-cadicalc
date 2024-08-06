import sys
import os

sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), "..")))

from table import TableModel
from file import FileWindow
from PySide6 import QtWidgets
from PySide6.QtCore import Slot
from PySide6.QtWidgets import (
    QHBoxLayout,
    QSizePolicy,
    QPushButton,
    QFileDialog,
    QWidget,
    QTableView,
)


if __name__ == "__main__":

    class Widget(QWidget):
        def open_fd(self):
            self.file_window = FileWindow()
            self.file_window.show()

        def __init__(self):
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

        def __init__(self):
            super().__init__()

            # self.setCentralWidget(self.table)
            self.widget = Widget()
            self.setCentralWidget(self.widget)

    app = QtWidgets.QApplication(sys.argv)
    window = MainWindow()
    window.show()
    app.exec()
