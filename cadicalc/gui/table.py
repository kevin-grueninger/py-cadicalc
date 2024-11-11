"""Model to store patient data."""

from datetime import date
from types import UnionType
from typing import Any, Dict, Optional, Union, get_args, get_origin

from PySide6.QtCore import (
    Property,
    QAbstractListModel,
    QAbstractTableModel,
    QByteArray,
    QModelIndex,
    QPersistentModelIndex,
    Qt,
    Signal,
    Slot,
)

import cadicalc.patient.patient as cad_patient

# Define the primitive types
PrimitiveTypes = (int, float, str, bool, date)


# TODO refactor and move to gui module
class PatientDataModel(QAbstractListModel):
    """Model to store patient data."""

    # pylint: disable=invalid-name # overriden names do not conform to snake_case
    patientLoaded = Signal()

    NameRole = Qt.ItemDataRole.UserRole + 1  # role to access the row name
    ValueRole = Qt.ItemDataRole.UserRole + 2  # role to access the row value
    TypeRole = Qt.ItemDataRole.UserRole + 3  # role to access the row type

    def __init__(self, patient: cad_patient.Patient | None = None) -> None:
        super().__init__()
        self._data = patient.as_value_dict() if patient else {}
        self._patient = patient
        self.patient_props = self.PatientProps(patient)

    def data(
        self,
        index: QModelIndex | QPersistentModelIndex,
        role: int = Qt.ItemDataRole.DisplayRole,
    ) -> Optional[cad_patient.ParameterValue]:
        """Return the data for the given index and role."""
        if not index.isValid():
            return None
        patient = list(self._data.items())[index.row()]
        match role:
            case self.NameRole:
                return patient[0]
            case self.ValueRole:
                return patient[1]
            case self.TypeRole:
                return self._get_type_role(patient[0])
            case _:
                return None

    def _get_type_role(self, patient_key: str) -> str:
        """Retrieve the type of the value from the Parameters dataclass."""
        if "." in patient_key:
            return self._get_nested_type(patient_key)
        else:
            return self._get_direct_type(patient_key)

    def _get_nested_type(self, patient_key: str) -> str:
        nested_type = patient_key.split(".")
        parameter_field = cad_patient.Parameters.__dataclass_fields__.get(nested_type[0])
        if parameter_field is None:
            raise ValueError(
                f"Parameter `{nested_type[0]}` not found in nested type `{patient_key}`."
            )
        param_type = parameter_field.type
        for field in nested_type[1:]:
            if get_origin(param_type) is not None:
                param_type = get_args(param_type)[0]
            param_field = param_type.__dataclass_fields__.get(field)
            if param_field is None:
                raise ValueError(f"Parameter `{field}` not found in nested type `{nested_type}`.")
            param_type = param_field.type
        return resolve_type(param_type)

    def _get_direct_type(self, patient_key: str) -> str:
        parameter_field = cad_patient.Parameters.__dataclass_fields__.get(patient_key)
        if parameter_field is None:
            raise ValueError(f"Parameter `{patient_key}` not found in Parameters dataclass.")
        return resolve_type(parameter_field.type)

    def rowCount(self, parent: QModelIndex | QPersistentModelIndex | None = None) -> int:
        """Return the number of rows in the model."""
        return len(self._data)

    def roleNames(self) -> dict[int, QByteArray]:
        """Return the roles used by the model."""
        roles = super().roleNames()
        roles[self.NameRole] = QByteArray(b"name")
        roles[self.ValueRole] = QByteArray(b"value")
        roles[self.TypeRole] = QByteArray(b"type")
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


def get_type_name(t: Union[type, UnionType]) -> str:
    """Return the name of the type or union type.

    Args:
        t: The type or union type to get the name of.

    Returns:
        The name of the type or union type as a string.
    """
    if hasattr(t, "__name__"):
        if hasattr(t, "__origin__") and hasattr(t, "__args__"):
            args = ", ".join(get_type_name(arg) for arg in t.__args__)
            return f"{t.__origin__.__name__}[{args}]"  # type: ignore
        return t.__name__  # type: ignore
    elif isinstance(t, UnionType):
        return " | ".join([get_type_name(x) for x in t.__args__])
    elif hasattr(t, "__module__") and hasattr(t, "__qualname__"):
        module = t.__module__
        qualname = t.__qualname__
        return f"{module}.{qualname}"
    return str(t)


def resolve_type(t: Union[type, UnionType]) -> str:
    """Recursively resolve the type until a primitive field is found.

    Args:
        t: The type or union type to resolve.

    Returns:
        The resolved type name as a string.
    """
    if get_origin(t) is not None:
        origin = get_origin(t)
        args = get_args(t)
        if origin and args:
            resolved_args = ", ".join(resolve_type(arg) for arg in args)
            return f"{origin.__name__}[{resolved_args}]"
    if isinstance(t, PrimitiveTypes):
        return t.__name__
    if hasattr(t, "__args__"):
        return " | ".join(resolve_type(arg) for arg in t.__args__)
    if hasattr(t, "__module__") and hasattr(t, "__qualname__"):
        module = t.__module__
        qualname = t.__qualname__
        return f"{module}.{qualname}"
    return get_type_name(t)


class TableModel(QAbstractTableModel):
    def __init__(self, parent=None):
        super().__init__(parent)
        self._data = []
        self._headers = ["Parameter", "Value"]

    def _format_complex_data(self, value: Any) -> Any:
        """Convert Python objects to QML-friendly format."""
        if hasattr(value, "__dict__"):
            return {k: self._format_complex_data(v) for k, v in value.__dict__.items()}
        elif isinstance(value, (list, tuple)):
            return [self._format_complex_data(v) for v in value]
        elif isinstance(value, dict):
            return {k: self._format_complex_data(v) for k, v in value.items()}
        return str(value)

    def data(
        self,
        index: QModelIndex | QPersistentModelIndex,
        role: int = Qt.ItemDataRole.DisplayRole,
    ) -> Optional[str]:
        if not index.isValid():
            return None

        row = index.row()
        col = index.column()

        if role == Qt.ItemDataRole.DisplayRole:
            if col == 0:
                return self._data[row]["name"]
            else:
                value = self._data[row]["value"]
                return self._format_complex_data(value)
        elif role == Qt.ItemDataRole.UserRole:  # For type information
            return self._get_type_role(self._data[row]["name"])

        return None

    def _get_type_role(self, patient_key: str) -> str:
        """Retrieve the type of the value from the Parameters dataclass."""
        if "." in patient_key:
            return self._get_nested_type(patient_key)
        else:
            return self._get_direct_type(patient_key)

    def _get_nested_type(self, patient_key: str) -> str:
        nested_type = patient_key.split(".")
        parameter_field = cad_patient.Parameters.__dataclass_fields__.get(nested_type[0])
        if parameter_field is None:
            raise ValueError(
                f"Parameter `{nested_type[0]}` not found in nested type `{patient_key}`."
            )
        param_type = parameter_field.type
        for field in nested_type[1:]:
            if get_origin(param_type) is not None:
                param_type = get_args(param_type)[0]
            param_field = param_type.__dataclass_fields__.get(field)
            if param_field is None:
                raise ValueError(f"Parameter `{field}` not found in nested type `{nested_type}`.")
            param_type = param_field.type
        return resolve_type(param_type)

    def _get_direct_type(self, patient_key: str) -> str:
        parameter_field = cad_patient.Parameters.__dataclass_fields__.get(patient_key)
        if parameter_field is None:
            raise ValueError(f"Parameter `{patient_key}` not found in Parameters dataclass.")
        return resolve_type(parameter_field.type)

    def set_data(self, patient_data: Dict[str, Any]) -> None:
        """Set the model data directly from patient data."""
        self.beginResetModel()
        self._data = [{"name": key, "value": value} for key, value in patient_data.items()]
        self.endResetModel()
