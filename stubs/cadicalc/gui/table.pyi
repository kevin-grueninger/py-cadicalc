import cadicalc.patient.patient as cad_patient
from PySide6.QtCore import QAbstractListModel, QByteArray, QModelIndex, QPersistentModelIndex
from _typeshed import Incomplete

class PatientDataModel(QAbstractListModel):
    """Model to store patient data."""

    patientLoaded: Incomplete
    NameRole: Incomplete
    ValueRole: Incomplete
    patient_props: Incomplete
    def __init__(self, patient: cad_patient.Patient | None = None) -> None: ...
    def data(
        self, index: QModelIndex | QPersistentModelIndex, role: int = ...
    ) -> None | cad_patient.ParameterValue:
        """Return the data for the given index and role."""
    def rowCount(self, parent: QModelIndex | QPersistentModelIndex | None = None) -> int:
        """Return the number of rows in the model."""
    def roleNames(self) -> dict[int, QByteArray]:
        """Return the roles used by the model."""
    def load_patient(self, patient: cad_patient.Patient) -> None:
        """Load the patient data into the model."""
    def get_field(self, field: str) -> str:
        """Return the value of the given field."""
    def name(self) -> str:
        """Qml prop for the patient's name."""
    def dob(self) -> str:
        """Qml prop for the patient's name."""
    def is_loaded(self) -> bool:
        """Return whether the model has patient data."""
    def set_props(self) -> None:
        """Set the patient properties."""
    class PatientProps:
        """Properties of the patient data model.

        Nested class to expose patient data as properties.
        """

        name: Incomplete
        age: Incomplete
        def __init__(self, patient: cad_patient.Patient | None = None) -> None: ...
