"""Model for the log view."""

from PySide6.QtCore import QAbstractListModel, QByteArray, QModelIndex, Qt


class LogModel(QAbstractListModel):
    """Model for the log view."""

    LogRole = Qt.UserRole + 1  # role to access the log message

    def __init__(self, log_list: list[str]) -> None:
        super().__init__()
        self._data = log_list

    def data(self, index: QModelIndex, role: int = Qt.DisplayRole) -> None | str:
        """Return the data for the given index and role."""
        if not index.isValid() or role != self.LogRole:
            return None
        return self._data[index.row()]

    def rowCount(self, parent: QModelIndex | None = None) -> int:
        """Return the number of rows in the model."""
        if parent is None:
            parent = QModelIndex()
        return len(self._data)

    def roleNames(self) -> dict[int, QByteArray]:
        """Return the role names."""
        return {self.LogRole: b"text"}
