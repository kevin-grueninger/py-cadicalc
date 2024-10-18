import cadicalc.patient.patient as cad_patient
from PySide6.QtCore import QAbstractListModel, QByteArray, QModelIndex, QPersistentModelIndex
from _typeshed import Incomplete

class PatientDataModel(QAbstractListModel):
    """Model to store patient data."""
    NameRole: Incomplete
    ValueRole: Incomplete
    def __init__(self, patient: cad_patient.Patient | None = None) -> None: ...
    def data(self, index: QModelIndex | QPersistentModelIndex, role: int = ...) -> None | cad_patient.ParameterValue:
        """Return the data for the given index and role."""
    def rowCount(self, parent: QModelIndex | QPersistentModelIndex | None = None) -> int:
        """Return the number of rows in the model."""
    def roleNames(self) -> dict[int, QByteArray]:
        """Return the roles used by the model."""
    def load_patient(self, patient: cad_patient.Patient) -> None:
        """Load the patient data into the model."""
