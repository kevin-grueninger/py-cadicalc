from PySide6.QtWidgets import QDialog, QMainWindow
from _typeshed import Incomplete

class FileWindow(QMainWindow):
    dialog: Incomplete
    mode: Incomplete
    def __init__(self) -> None: ...
    def on_finished(self, result: QDialog.DialogCode) -> None: ...
