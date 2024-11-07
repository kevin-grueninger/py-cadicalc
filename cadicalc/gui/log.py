"""Model for the log view."""

from typing import Optional

from PySide6.QtCore import (
    QAbstractListModel,
    QByteArray,
    QModelIndex,
    QPersistentModelIndex,
    Qt,
)


class LogModel(QAbstractListModel):
    """Model for the log view."""

    LogRole = Qt.ItemDataRole.UserRole + 1  # role to access the log message

    def __init__(self, log_list: list[tuple[str, str]]) -> None:
        super().__init__()
        self._data = log_list

    def data(
        self,
        index: QModelIndex | QPersistentModelIndex,
        role: int = Qt.ItemDataRole.DisplayRole,
    ) -> Optional[str]:
        """Return the data for the given index and role."""
        if not index.isValid():
            return None
        if role == self.LogRole:
            return self._data[index.row()][1]
        # role to access the log level
        elif role == Qt.ItemDataRole.UserRole + 2:
            return self._data[index.row()][0]
        return None

    def rowCount(
        self, parent: Optional[QModelIndex | QPersistentModelIndex] = None
    ) -> int:
        """Return the number of rows in the model."""
        return len(self._data)

    def roleNames(self) -> dict[int, QByteArray]:
        """Return the roles used by the model."""
        roles = super().roleNames()
        roles[self.LogRole] = QByteArray(b"text")
        roles[Qt.ItemDataRole.UserRole + 2] = QByteArray(b"type")
        return roles
