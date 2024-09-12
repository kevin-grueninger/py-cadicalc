"""Model to store patient data."""

import logging
from typing import Any, Dict, Iterable, Tuple

from PySide6.QtCore import QAbstractListModel, QByteArray, QModelIndex, Qt, Slot


class PatientDataModel(QAbstractListModel):
    """Model to store patient data."""

    # pylint: disable=invalid-name # overriden names do not conform to snake_case

    NameRole = Qt.UserRole + 1  # role to access the row name
    ValueRole = Qt.UserRole + 2  # role to access the row value

    def __init__(self, test_records: Iterable[Tuple[str, str]] | None = None) -> None:
        super().__init__()
        self._data = test_records or []

    def data(self, index: QModelIndex, role: Qt.UserRole) -> None | Any:  # noqa: ANN401
        """Return the data for the given index and role."""
        if not index.isValid():
            return None
        patient = self._data[index.row()]
        match role:
            case self.NameRole:
                return patient["name"]
            case self.ValueRole:
                return patient["value"]
            case _:
                return None

    def rowCount(self, parent: QModelIndex | None = None) -> int:
        """Return the number of rows in the model."""
        if parent is None:
            parent = QModelIndex()
        return len(self._data)

    def roleNames(self) -> Dict[int, QByteArray]:
        """Return the roles used by the model."""
        roles = super().roleNames()
        roles[self.NameRole] = b"name"
        roles[self.ValueRole] = b"value"
        return roles

    @Slot(str, str)
    def add_row(self, name: str, value: str) -> None:
        """Add a row to the model."""
        logging.debug("Adding row `%s` with value `%s`.", name, value)
        self.beginInsertRows(QModelIndex(), self.rowCount(), self.rowCount())
        self._data.append({"name": name, "value": value})
        self.endInsertRows()

    @Slot()
    def clear_rows(self) -> None:
        """Clear all rows from the model."""
        self.beginRemoveRows(QModelIndex(), 0, self.rowCount() - 1)
        self._data.clear()
        self.endRemoveRows()
