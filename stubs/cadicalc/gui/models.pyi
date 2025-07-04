from _typeshed import Incomplete
from PySide6.QtCore import (
    QAbstractListModel,
    QByteArray,
    QModelIndex,
    QObject,
    QPersistentModelIndex,
)

from .. import logic as logic
from .. import resource as resource
from .. import translate as translate
from .. import util as util
from ..patient import Parameters as Parameters
from ..patient import Patient as Patient
from ..patient.medical_data.demographics import Dob as Dob
from ..util import SimpleTableType as SimpleTableType
from ..validators import validate_field as validate_field
from .convert import dict_to_data as dict_to_data
from .core import Bridge as Bridge

class ScoreBridge(Bridge, QObject):
    """Bridge to expose the scores to QML."""
    def __init__(self, score: logic.Score) -> None: ...
    def score(self) -> int: ...
    def grade(self) -> str: ...

class PatientDataModel(Bridge, QAbstractListModel):
    """Model to store patient data."""

    patientLoaded: Incomplete
    dataChanged: Incomplete
    scoreChanged: Incomplete
    NameRole: Incomplete
    ValueRole: Incomplete
    TypeRole: int
    patient_props: Incomplete
    def __init__(self, patient: Patient | None = None) -> None: ...
    def data(
        self, index: QModelIndex | QPersistentModelIndex, role: int = ...
    ) -> SimpleTableType | dict | None:
        """Return the data for the given index and role."""
    def rowCount(self, parent: QModelIndex | QPersistentModelIndex | None = None) -> int:
        """Return the number of rows in the model."""
    def roleNames(self) -> dict[int, QByteArray]:
        """Return the roles used by the model."""
    def load_patient(self, patient: Patient) -> None:
        """Load the patient data into the model."""
    def get_field(self, field: str) -> str:
        """Return the value of the given field."""
    def setField(self, field: str, value: dict) -> dict:
        """Set the value of the given field, with validation."""
    def name(self) -> str | None:
        """Qml prop for the patient's name."""
    def dob(self) -> str:
        """Qml prop for the patient's name."""
    def is_loaded(self) -> bool:
        """Return whether the model has patient data."""
    def score(self) -> ScoreBridge:
        """Return the score of the patient."""
    def clear_score(self) -> None:
        """Clear the score of the patient."""
    def set_props(self) -> None:
        """Set the patient properties."""
    def calculate_chadsvasc(self) -> ScoreBridge:
        """Calculate the CHA₂DS₂-VASc score."""
    def calculate_smart(self) -> ScoreBridge:
        """Calculate the SMART score."""
    def calculate_bcnbio(self, model: int) -> ScoreBridge:
        """Calculate the CHA₂DS₂-VASc score."""
    def get_bcn_bio_graph_data(self) -> list:
        """Get the data for the BCN-BIO graph."""
    def get_smart_graph_data(self) -> list:
        """Get the data for the SMART graph."""
    def get_graph_data(self, keys: list[str]) -> list[dict]:
        """Map the keys to the graph data."""
    def reset(self) -> None:
        """Reset the model."""
    class PatientProps:
        """Properties of the patient data model.

        Nested class to expose patient data as properties.
        """

        name: Incomplete
        age: Incomplete
        def __init__(self, patient: Patient | None = None) -> None: ...

class TableModel(Bridge, QAbstractListModel):
    """Model Bridge to display a generic Table from a dict of values."""

    dataChanged: Incomplete
    NameRole: Incomplete
    ValueRole: Incomplete
    TypeRole: int
    def __init__(self) -> None: ...
    def load(self, data: dict) -> None:
        """Load the data into the model."""
    def load_resource(self, resource_name: str) -> None:
        """Load a resource from the resource manager."""
    def data(
        self, index: QModelIndex | QPersistentModelIndex, role: int = ...
    ) -> SimpleTableType | dict | None:
        """Return the data for the given index and role."""
    def hasData(self) -> bool:
        """Check if the model has data."""
    def rowCount(self, parent: QModelIndex | QPersistentModelIndex | None = None) -> int:
        """Return the number of rows in the model."""
    def roleNames(self) -> dict[int, QByteArray]:
        """Return the roles used by the model."""

class LogModel(Bridge, QAbstractListModel):
    """Model for the log view."""

    LogRole: Incomplete
    def __init__(self, log_list: list[tuple[str, str]]) -> None: ...
    def data(self, index: QModelIndex | QPersistentModelIndex, role: int = ...) -> str | None:
        """Return the data for the given index and role."""
    def rowCount(self, parent: QModelIndex | QPersistentModelIndex | None = None) -> int:
        """Return the number of rows in the model."""
    def roleNames(self) -> dict[int, QByteArray]:
        """Return the roles used by the model."""

class TableRowBridge(Bridge, QObject):
    """Bridge for individual table rows."""
    def __init__(self) -> None: ...
