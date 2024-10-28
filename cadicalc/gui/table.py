"""Model to store patient data."""

from typing import Any

from PySide6.QtCore import (
    Property,
    QAbstractListModel,
    QByteArray,
    QModelIndex,
    QPersistentModelIndex,
    Qt,
    Signal,
    Slot,
)

import cadicalc.patient.patient as cad_patient


# TODO refactor and move to gui module
class PatientDataModel(QAbstractListModel):
    """Model to store patient data."""

    # pylint: disable=invalid-name # overriden names do not conform to snake_case
    patientLoaded = Signal()

    NameRole = Qt.ItemDataRole.UserRole + 1  # role to access the row name
    ValueRole = Qt.ItemDataRole.UserRole + 2  # role to access the row value

    def __init__(self, patient: cad_patient.Patient | None = None) -> None:
        super().__init__()
        self._data = patient.as_value_dict() if patient else {}
        self._patient = patient
        self.patient_props = self.PatientProps(patient)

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
        self._patient = patient
        self.set_props()
        self.endResetModel()
        self.patientLoaded.emit()

    @Slot(str, result=str)  # type: ignore
    def get_field(self, field: str) -> str:
        """Return the value of the given field."""
        if self._patient is None:
            raise ValueError("No patient data loaded.")
        if not hasattr(self.patient_props, field):
            raise ValueError(f"Attribute `{field}` not found.")
        field_value = self.patient_props.__getattribute__(field)()
        return str(field_value)

    @Property(str)  # type: ignore
    def name(self) -> str:
        """Qml prop for the patient's name."""
        return self.patient_props.name()  # type: ignore

    @Property(str)  # type: ignore
    def dob(self) -> str:
        """Qml prop for the patient's name."""
        return str(self.patient_props.dob())  # type: ignore

    @Property(bool)  # type: ignore
    def is_loaded(self) -> bool:
        """Return whether the model has patient data."""
        return self._patient is not None

    def set_props(self) -> None:
        """Set the patient properties."""
        self.patient_props = self.PatientProps(self._patient)

    # expose patiend data as properties
    class PatientProps:
        """Properties of the patient data model.

        Nested class to expose patient data as properties.
        """

        def __init__(self, patient: cad_patient.Patient | None = None) -> None:
            self._patient = patient

            # get the patient class' data and expose it as properties
            self.name = lambda: self._patient.__getattribute__("name")
            self.age = lambda: self._patient.age()  # type: ignore

            if self._patient is not None:
                attribs = self._patient.parameters.__dataclass_fields__.keys()
                for attrib in attribs:

                    def _getter(attrib: str = attrib) -> Any:  # noqa: ANN401
                        if self._patient is None:
                            return None
                        return self._patient.parameters.__getattribute__(attrib)

                    setattr(self, attrib, _getter)
