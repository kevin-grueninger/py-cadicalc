from PySide6.QtCore import QAbstractListModel, QByteArray as QByteArray, QModelIndex, Qt
from _typeshed import Incomplete
from typing import Any, Iterable

class PatientDataModel(QAbstractListModel):
    """Model to store patient data."""
    NameRole: Incomplete
    ValueRole: Incomplete
    def __init__(self, test_records: Iterable[tuple[str, str]] | None = None) -> None: ...
    def data(self, index: QModelIndex, role: Qt.UserRole) -> None | Any:
        """Return the data for the given index and role."""
    def rowCount(self, parent: QModelIndex | None = None) -> int:
        """Return the number of rows in the model."""
    def roleNames(self) -> dict[int, QByteArray]:
        """Return the roles used by the model."""
    def add_row(self, name: str, value: str) -> None:
        """Add a row to the model."""
    def clear_rows(self) -> None:
        """Clear all rows from the model."""
