"""Model for the log view."""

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

    def __init__(self, log_list: list[str]) -> None:
        super().__init__()
        self._data = log_list

    def data(
        self,
        index: QModelIndex | QPersistentModelIndex,
        role: int = Qt.ItemDataRole.DisplayRole,
    ) -> None | str:
        """Return the data for the given index and role."""
        if not index.isValid() or role != self.LogRole:
            return None
        return self._data[index.row()]

    def rowCount(
        self, parent: QModelIndex | QPersistentModelIndex | None = None
    ) -> int:
        """Return the number of rows in the model."""
        return len(self._data)

    def roleNames(self) -> dict[int, QByteArray]:
        """Return the roles used by the model."""
        roles = super().roleNames()
        roles[self.LogRole] = QByteArray(b"text")
        return roles
