"""Model to store patient data."""

from PySide6.QtCore import (
    QAbstractListModel,
    QByteArray,
    QModelIndex,
    QPersistentModelIndex,
    Qt,
)

import cadicalc.patient.patient as cad_patient


class PatientDataModel(QAbstractListModel):
    """Model to store patient data."""

    # pylint: disable=invalid-name # overriden names do not conform to snake_case

    NameRole = Qt.ItemDataRole.UserRole + 1  # role to access the row name
    ValueRole = Qt.ItemDataRole.UserRole + 2  # role to access the row value

    def __init__(self, patient: cad_patient.Patient | None = None) -> None:
        super().__init__()
        self._data = patient.as_value_dict() if patient else {}

    def data(
        self,
        index: QModelIndex | QPersistentModelIndex,
        role: int = Qt.ItemDataRole.DisplayRole,
    ) -> None | cad_patient.ParameterValue:
        """Return the data for the given index and role."""
        if not index.isValid():
            return None
        patient = list(self._data.items())[index.row()]
        match role:
            case self.NameRole:
                return patient[0]
            case self.ValueRole:
                return patient[1]
            case _:
                return None

    def rowCount(self, parent: QModelIndex | QPersistentModelIndex | None = None) -> int:
        """Return the number of rows in the model."""
        if parent is None:
            parent = QModelIndex()
        return len(self._data)

    def roleNames(self) -> dict[int, QByteArray]:
        """Return the roles used by the model."""
        roles = super().roleNames()
        roles[self.NameRole] = QByteArray(b"name")
        roles[self.ValueRole] = QByteArray(b"value")
        return roles

    def load_patient(self, patient: cad_patient.Patient) -> None:
        """Load the patient data into the model."""
        self.beginResetModel()
        self._data = patient.as_value_dict()
        self.endResetModel()
