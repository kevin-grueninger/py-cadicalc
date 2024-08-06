from PySide6 import QtCore
from PySide6.QtWidgets import QMainWindow, QFileDialog, QApplication, QDialog


class FileWindow(QMainWindow):

    def __init__(self) -> None:
        QMainWindow.__init__(self, mode=QFileDialog.Directory)  # type: ignore
        self.dialog = QFileDialog(self)

        self.mode = mode # type: ignore
        self.dialog.setFileMode(self.mode)
        self.dialog.setWindowTitle("Open folder...")

        self.dialog.finished.connect(self.on_finished)

    @QtCore.Slot(QDialog.DialogCode)
    def on_finished(
        self,
        result: QDialog.DialogCode,
    ) -> None:
        if result == QDialog.Accepted:  # type: ignore
            print("Accepted")
        else:  # QDialog.Rejected
            print("Rejected")


if __name__ == "__main__":
    app = QApplication([])

    window = FileWindow()
    window.show()

    window.dialog.open()

    app.exec()
