"""The GUI components of the program."""

import logging
import sys
from datetime import date, datetime
from enum import Enum
from pathlib import Path
from typing import Any, Dict, Optional, get_args, get_origin

import aenum
from PySide6.QtCore import (
    Property,
    QAbstractListModel,
    QAbstractTableModel,
    QByteArray,
    QModelIndex,
    QObject,
    QPersistentModelIndex,
    Qt,
    QUrl,
    Signal,
    Slot,
)

from . import file, logic, parameters, patient, resource
from .parameters import Parameters
from .patient import Patient
from .util import AsDict, MaybeUnknown, resolve_type

# package root dir of cadicalc
# we ignore the type here because we know that the module is always imported from the package
_GUI_RESOURCE_ROOT = Path(sys.modules["cadicalc"].__file__).parent / ".." / "resources" / "gui"  # type: ignore


def _get_type_role(patient_key: str) -> str:
    """Retrieve the type of the value from the Parameters dataclass."""
    if "." in patient_key:
        return _get_nested_type(patient_key)
    else:
        return _get_direct_type(patient_key)


def _get_nested_type(patient_key: str) -> str:
    nested_type = patient_key.split(".")
    parameter_field = Parameters.__dataclass_fields__.get(nested_type[0])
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
            raise ValueError(
                f"Parameter `{field}` not found in nested type `{nested_type}`."
            )
        param_type = param_field.type
    return resolve_type(param_type)


def _get_direct_type(patient_key: str) -> str:
    parameter_field = Parameters.__dataclass_fields__.get(patient_key)
    if parameter_field is None:
        raise ValueError(
            f"Parameter `{patient_key}` not found in Parameters dataclass."
        )
    return resolve_type(parameter_field.type)


class TableDataTypes(Enum):
    """Enum for the types of data in the table."""

    SIMPLE = "Simple"
    DICT = "Dict"


class TableData(QObject):
    """Base class for data to be displayed in a table."""

    @Property(str)  # type: ignore
    def name(self) -> str:
        """The name of the Data field."""
        raise NotImplementedError

    @Property(str)  # type: ignore
    def fieldType(self) -> str:
        """The type of the Data field."""
        raise NotImplementedError


class SimpleTableData(TableData):
    """Simple table data with a name and value."""

    valueChanged = Signal()

    def __init__(self, name: str, value: str) -> None:
        super().__init__()
        self._name = name
        self._value = value

    @Property(str)  # type: ignore
    def name(self) -> str:
        """The name of the Data field."""
        return self._name

    @Property(str, notify=valueChanged)  # type: ignore
    def value(self) -> str:
        """The value of the Data field."""
        return self._value

    @Property(str, notify=valueChanged)  # type: ignore
    def fieldType(self) -> str:
        """The type of the Data field."""
        return TableDataTypes.SIMPLE.value


class DictTableData(TableData):
    """Table data from a dictionary of values."""

    valueChanged = Signal()

    def __init__(self, name: str, data: dict[str, Any]) -> None:
        super().__init__()
        self._name = name
        self._data = data

    @Property(dict, notify=valueChanged)  # type: ignore
    def data(self) -> dict[str, Any]:
        """The data to be displayed in the table."""
        return self._data

    @Property(str)  # type: ignore
    def name(self) -> str:
        """The name of the Data field."""
        return self._name

    @Property(str, notify=valueChanged)  # type: ignore
    def fieldType(self) -> str:
        """The type of the Data field."""
        return TableDataTypes.DICT.value


def get_table_data(key: str, data: Any) -> TableData:  # noqa: ANN401
    """Convert data to TableData."""
    if isinstance(data, MaybeUnknown):
        # upack the MaybeUnknown
        data = data.data
        # get the inner type
    if data is None:
        return SimpleTableData(key, "Unknown")
    if isinstance(data, (int, float, str, bool, date, datetime, Enum, aenum.Enum)):
        return SimpleTableData(key, to_simple_table_data(data))
    elif isinstance(data, (dict, AsDict)):
        return DictTableData(key, to_dict_table_data(data))
    else:
        raise ValueError(
            f"Data type `{type(data)}` not supported for conversion to TableData."
        )


def to_simple_table_data(data: Any) -> Any:  # noqa: ANN401
    """Convert data to SimpleTableData."""
    # check data is a simple type, or a wrapper of a simple type
    simple_data_types = (
        str,
        int,
        float,
        bool,
        date,
        datetime,
    )
    if isinstance(data, simple_data_types):
        return data
    elif isinstance(data, MaybeUnknown) and isinstance(data.data, simple_data_types):
        return data.data
    elif isinstance(data, Enum):
        return data.value
    else:
        raise ValueError(
            f"Data type `{type(data)}` not supported for conversion to SimpleTableData."
        )


def to_dict_table_data(data: Any) -> Any:  # noqa: ANN401
    """Convert data to DictTableData."""
    # check data is a dict, or a wrapper of a dict or AsDict
    if isinstance(data, dict):
        return data
    elif isinstance(data, MaybeUnknown) and isinstance(data.data, AsDict):
        return data.data
    elif isinstance(data, AsDict):
        return data.as_dict()
    else:
        raise ValueError(
            f"Data type `{type(data)}` not supported for conversion to DictTableData."
        )


# TODO refactor and move to gui module
class PatientDataModel(QAbstractListModel):
    """Model to store patient data."""

    # pylint: disable=invalid-name # overriden names do not conform to snake_case
    patientLoaded = Signal()
    NameRole = Qt.ItemDataRole.UserRole + 1  # role to access the row name
    ValueRole = Qt.ItemDataRole.UserRole + 2  # role to access the row value

    def __init__(self, patient: Patient | None = None) -> None:
        super().__init__()
        self._keys = list(patient.parameters.__dict__.keys()) if patient else []
        self._patient = patient
        self.patient_props = self.PatientProps(patient)

    def data(
        self,
        index: QModelIndex | QPersistentModelIndex,
        role: int = Qt.ItemDataRole.DisplayRole,
    ) -> Optional[TableData] | str:
        """Return the data for the given index and role."""
        if not index.isValid():
            return None
        match role:
            case self.NameRole:
                return self._keys[index.row()]
            case self.ValueRole:
                if self._patient is None:
                    return None
                key = self._keys[index.row()]
                return get_table_data(key, self._patient.parameters.__dict__[key])
            case _:
                return None

    def rowCount(
        self, parent: QModelIndex | QPersistentModelIndex | None = None
    ) -> int:
        """Return the number of rows in the model."""
        return len(self._keys)

    def roleNames(self) -> dict[int, QByteArray]:
        """Return the roles used by the model."""
        roles = super().roleNames()
        roles[self.NameRole] = QByteArray(b"name")
        roles[self.ValueRole] = QByteArray(b"value")
        return roles

    def load_patient(self, patient: Patient) -> None:
        """Load the patient data into the model."""
        self.beginResetModel()
        self._keys = list(patient.parameters.__dict__.keys()) if patient else []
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

        def __init__(self, patient: Patient | None = None) -> None:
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


class MainBridge(QObject):
    """The main window of the program."""

    @Slot()
    def open_file_dialog(self) -> None:
        """Open the file dialog."""
        logging.debug("Open file dialog")

    @Slot(QUrl)
    def save_file(self, url: QUrl) -> bool:  # TODO return error type instead of bool
        """Save the file or open the save dialog."""
        filename = url.toLocalFile()
        logging.debug("Saving to file `%s`", filename)
        if not filename:
            logging.debug("No file selected.")
            return False

        _patient = resource.ResourceManager.instance()["data/patient"]

        if _patient is None:
            logging.warning("No patient data to save.")
            return False

        file_format = (Path(filename).suffix)[1:]
        if isinstance(_patient, patient.Patient):
            file.save_patient_data(_patient, Path(filename), file_format)

        return True

    @Slot(QUrl)
    def load_file(self, url: QUrl) -> None:
        """Open the file dialog to load a file."""
        filename: str = url.toLocalFile()
        logging.debug("Load file `%s`", filename)
        if not filename:
            logging.debug("No file selected.")
            return
        patient = file.import_patient_data(Path(filename))
        if patient is None:
            logging.warning("Failed to load patient data.")
            return
        if isinstance(patient, OSError):
            logging.error("Failed to load patient data: %s", patient)
            return
        resource.ResourceManager.instance().add_resource(
            "data/patient", resource.Resource(patient)
        )
        patient_data_model: object | None = resource.ResourceManager.instance()[
            "data/patientDataModel"
        ]
        if patient_data_model is not None and isinstance(
            patient_data_model, PatientDataModel
        ):
            patient_data_model.load_patient(patient)

    @Slot()
    def new_patient(
        self,
    ) -> None:
        """Create a new patient."""
        logging.debug("New patient")

    @Slot()
    def close_file(self) -> None:
        """Close the active file and clear the data, returning to a blank project."""
        logging.debug("Close file")

    @Slot()
    def print_file(self) -> None:
        """Print the file using the system's print dialog."""
        logging.debug("Print file")

    @Slot()
    def exit(self) -> None:
        """Clean up and exit the program."""
        logging.debug("Exit")


class TopbarBridge(QObject):
    """The programs header containing the menu bar and status displays."""

    @Slot()
    def open_profile(self) -> None:
        """Open the profile of the patient."""
        logging.debug("Open profile")


class TableRowBridge(QObject):
    """The bridge for the table row containing the patient's test data."""

    @Property(str)  # type: ignore
    def name(self) -> str:
        """The name of the test."""  # TODO remove dummy data
        return "Name"

    @Property(str)  # type: ignore
    def value(self) -> str:
        """The value of the test."""  # TODO remove dummy data
        return "Value"


class ChadsVascBridge(QObject):
    """The bridge for the CHA₂DS₂-VASc score."""

    @Slot()
    def calculateScore(self, patient: "patient.Patient") -> None:
        """Calculate the CHA₂DS₂-VASc score."""
        logging.debug("Calculating CHA₂DS₂-VASc Score")
        score = logic.chads_vasc(patient)
        logging.debug(f"CHA₂DS₂-VASc Score: {score}")


class BcnBioBridge(QObject):
    """The bridge for the BCN-BIO score."""

    @Slot()
    def calculateScore(self, patient: "patient.Patient") -> None:
        """Calculate the BCN-BIO score."""
        logging.debug("Calculating BCN-BIO Score")
        _patient = None  # Replace with actual patient data
        score = logic.bcn_bio(patient)
        logging.debug(f"BCN-BIO Score: {score}")


class SmartBridge(QObject):
    """The bridge for the SMART score."""

    @Slot()
    def calculateScore(self, patient: "patient.Patient") -> None:
        """Calculate the SMART score."""
        logging.debug("Calculating SMART Score")
        _patient = None  # Replace with actual patient data
        score = logic.smart(patient)
        logging.debug(f"SMART Score: {score}")


class Smart2Bridge(QObject):
    """The bridge for the SMART-2 score."""

    @Slot()
    def calculateScore(self, patient: "patient.Patient") -> None:
        """Calculate the SMART-2 score."""
        logging.debug("Calculating SMART-2 Score")
        _patient = None  # Replace with actual patient data
        score = logic.smart2(patient)
        logging.debug(f"SMART-2 Score: {score}")


class CreatePatientBridge(QObject):
    """The bridge for creating a new patient."""

    @Slot()
    def create_patient(self) -> None:
        """Create a new patient."""
        logging.debug("Creating new patient")

    @Slot(result="QStringList")  # type: ignore
    def get_patient_fields(self) -> list:
        """Get the field names of the patient attributes."""
        patient_info = resource.ResourceManager.instance()["data/text/display"][  # type: ignore
            "patient_info"
        ]
        return [
            patient_info[field]
            for field in patient.Patient.__dataclass_fields__.keys()
            if field != "parameters"  # TODO add get parameter names function in patient
        ]

    @Slot(result="QStringList")  # type: ignore
    def get_medical_fields(self) -> list:
        """Get the field names of the parameter attributes."""
        medical_data_display = resource.ResourceManager.instance()["data/text/display"][  # type: ignore
            "medical_data"
        ]
        parameter_fields = [
            medical_data_display[field]  # type: ignore
            for field in parameters.Parameters.__dataclass_fields__.keys()
        ]

        return parameter_fields


class ValidatorBridge(QObject):
    """The bridge for validating text input based on data type."""

    @Slot(str, str, result=bool)
    def validate(self, input_text: str, data_type: str) -> bool:
        """Validate the input text based on the data type."""
        # Iterate over Parameters dataclass's members and call validate function

        if len(input_text) < 3:
            logging.debug("Validation failed: Text is too short.")
            return False

        validator = resource.ResourceManager.instance()["data/validators"].get(data_type)  # type: ignore
        if validator is None:
            # No validator found, skip validation
            return True
        return validator(input_text)


class TableModel(QAbstractTableModel):
    """Model for displaying the patient data in a table."""

    def __init__(self, parent: QObject | None = None) -> None:
        super().__init__(parent)
        self._data = []
        self._headers = ["Parameter", "Value"]

    def _format_complex_data(
        self, value: dict | list | tuple | object | None
    ) -> str | list | dict:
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
    ) -> Optional[str] | dict | list:
        """Return the data for the given index and role."""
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
        parameter_field = Parameters.__dataclass_fields__.get(nested_type[0])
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
                raise ValueError(
                    f"Parameter `{field}` not found in nested type `{nested_type}`."
                )
            param_type = param_field.type
        return resolve_type(param_type)

    def _get_direct_type(self, patient_key: str) -> str:
        parameter_field = Parameters.__dataclass_fields__.get(patient_key)
        if parameter_field is None:
            raise ValueError(
                f"Parameter `{patient_key}` not found in Parameters dataclass."
            )
        return resolve_type(parameter_field.type)

    def set_data(self, patient_data: Dict[str, Any]) -> None:
        """Set the model data directly from patient data."""
        self.beginResetModel()
        self._data = [
            {"name": key, "value": value} for key, value in patient_data.items()
        ]
        self.endResetModel()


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
