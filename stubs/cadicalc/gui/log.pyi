from PySide6.QtCore import QAbstractListModel, QModelIndex, QPersistentModelIndex
from _typeshed import Incomplete

class LogModel(QAbstractListModel):
    """Model for the log view."""
    LogRole: Incomplete
    def __init__(self, log_list: list[str]) -> None: ...
    def data(self, index: QModelIndex | QPersistentModelIndex, role: int = ...) -> None | str:
        """Return the data for the given index and role."""
    def rowCount(self, parent: QModelIndex | QPersistentModelIndex | None = None) -> int:
        """Return the number of rows in the model."""
