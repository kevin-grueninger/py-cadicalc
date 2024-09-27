from PySide6.QtCore import QAbstractListModel, QByteArray as QByteArray, QModelIndex
from _typeshed import Incomplete

class LogModel(QAbstractListModel):
    """Model for the log view."""
    LogRole: Incomplete
    def __init__(self, log_list: list[str]) -> None: ...
    def data(self, index: QModelIndex, role: int = ...) -> None | str:
        """Return the data for the given index and role."""
    def rowCount(self, parent: QModelIndex | None = None) -> int:
        """Return the number of rows in the model."""
    def roleNames(self) -> dict[int, QByteArray]:
        """Return the role names."""
