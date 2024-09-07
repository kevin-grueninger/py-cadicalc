from _typeshed import Incomplete
from PySide6.QtCore import Qt as Qt
from PySide6.QtWidgets import QPushButton as QPushButton
from PySide6.QtWidgets import QToolBar, QWidget

class Header(QToolBar):
    menu_bar: Incomplete
    file_button: Incomplete
    main_layout: Incomplete
    def __init__(self, parent: QWidget | None) -> None: ...
    def file_button_pressed(self, s) -> None: ...
