""" 
The programs header containing the menu bar and status displays
"""

import sys

from PySide6.QtCore import Qt
from PySide6.QtWidgets import (
    QWidget,
    QMainWindow,
    QApplication,
    QMenuBar,
    QMenu,
    QPushButton,
    QHBoxLayout,
    QSizePolicy,
    QToolBar,
)


class Header(QToolBar):

    def __init__(self, parent: QWidget | None) -> None:
        super().__init__(parent)
        self.menu_bar = QMenuBar()
        self.menu_bar.addMenu("ABCD")
        self.file_button = QMenu("File", self.menu_bar)
        # self.file_button.clicked.connect(self.file_button_pressed)
        self.main_layout = QHBoxLayout()
        size = QSizePolicy()

        # self.file_button.setText("File")

    def file_button_pressed(self, s):
        print("Pressed")


if __name__ == "__main__":

    class MainWindow(QMainWindow):
        def __init__(self):
            super().__init__()
            self.widget = Header(self)
            self.addToolBar(self.widget.menu_bar)
            self.setCentralWidget(self.widget)

    app = QApplication(sys.argv)
    window = MainWindow()
    window.show()
    app.exec()
