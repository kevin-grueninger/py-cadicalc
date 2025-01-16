"""The GUI components of the program."""

import logging
import sys
from dataclasses import fields, is_dataclass
from datetime import date, datetime
from enum import Enum
from pathlib import Path
from typing import Any, Optional, get_args, get_origin

import aenum
from PySide6.QtCore import (
    Property,
    QAbstractListModel,
    QByteArray,
    QDate,
    QDateTime,
    QModelIndex,
    QObject,
    QPersistentModelIndex,
    Qt,
    QTime,
    QUrl,
    Signal,
    Slot,
)

from . import file, logic, parameters, patient, resource, translate, util
from .medical_data import Dob
from .parameters import Parameters
from .patient import Patient
from .util import AsDict, Concentration, Dosage, Drug, MaybeUnknown, SimpleTableType, resolve_type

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
        raise ValueError(f"Parameter `{nested_type[0]}` not found in nested type `{patient_key}`.")
    param_type = parameter_field.type
    for field in nested_type[1:]:
        if get_origin(param_type) is not None:
            param_type = get_args(param_type)[0]
        param_field = param_type.__dataclass_fields__.get(field)
        if param_field is None:
            raise ValueError(f"Parameter `{field}` not found in nested type `{nested_type}`.")
        param_type = param_field.type
    return resolve_type(param_type)


def _get_direct_type(patient_key: str) -> str:
    parameter_field = Parameters.__dataclass_fields__.get(patient_key)
    if parameter_field is None:
        raise ValueError(f"Parameter `{patient_key}` not found in Parameters dataclass.")
    return resolve_type(parameter_field.type)


class TableDataType(Enum):
    """Enum for the types of data in the table."""

    SIMPLE = "Simple"
    DICT = "Dict"


def get_cell_type(parameter: Any) -> TableDataType:
    """Get the type of the cell in the table."""
    # first, if the parameter is a maybe unknown, check the type of the data
    if parameter is None:
        return TableDataType.SIMPLE

    if isinstance(parameter, MaybeUnknown):
        parameter = parameter.data

    if (
        isinstance(parameter, (*util.simple_table_types, Dob))
        or util.resolve_type(type(parameter)) in util.simple_table_types
    ):
        return TableDataType.SIMPLE
    return TableDataType.DICT


def get_table_data(parameter: Any) -> SimpleTableType | dict:
    """Get the data for the table."""
    if parameter is None:
        return None
    match get_cell_type(parameter):
        case TableDataType.SIMPLE:
            if isinstance(parameter, (Enum, aenum.Enum)):
                return parameter.value  # type: ignore
            elif isinstance(parameter, Dob):
                return parameter.date_of_birth
            return parameter
        case TableDataType.DICT:
            if isinstance(parameter, AsDict):
                return parameter.as_dict()
            elif isinstance(parameter, dict):
                return parameter
            else:
                raise ValueError(f"Invalid data type for table: {type(parameter)}")


def to_qt_type(value: Any) -> Any:
    """Recursively convert Python types to their Qt equivalents."""
    # Handle None
    if value is None:
        return None

    # Handle primitive types
    match value:
        case date():
            return value.isoformat()
        case datetime():
            return QDateTime(
                QDate(value.year, value.month, value.day),
                QTime(value.hour, value.minute, value.second, value.microsecond // 1000),
            )
        case Enum():
            return value.value

    # Handle collections recursively
    if isinstance(value, dict):
        return {k: str(to_qt_type(v)) for k, v in value.items()}
    if isinstance(value, (list, tuple, set)):
        return ", ".join(to_qt_type(item) for item in value)
    if isinstance(value, MaybeUnknown):
        if value.data is None:
            return "Unknown"
        return to_qt_type(value.data)
    if isinstance(value, (Drug, Dosage, Concentration)):
        return str(value)
    # Handle dataclasses
    if is_dataclass(value):
        return {field.name: to_qt_type(getattr(value, field.name)) for field in fields(value)}

    # Return unchanged for other types
    return value


class ScoreBridge(QObject):
    def __init__(self, score: logic.Score) -> None:
        super().__init__()

        self._score: logic.Score = score

    @Property(int, constant=True)
    def score(self) -> int:
        return int(self._score.score)

    @Property(str, constant=True)
    def grade(self) -> str:
        return self._score.grade.name

    def __str__(self) -> str:
        return super().__str__()


class PatientDataModel(QAbstractListModel):
    """Model to store patient data."""

    # pylint: disable=invalid-name # overriden names do not conform to snake_case
    patientLoaded = Signal()
    dataChanged = Signal()
    NameRole = Qt.ItemDataRole.UserRole + 1  # role to access the row name
    ValueRole = Qt.ItemDataRole.UserRole + 2  # role to access the row value
    TypeRole: int = Qt.ItemDataRole.UserRole + 3  # role to access the row type

    def __init__(self, patient: Patient | None = None) -> None:
        super().__init__()
        self._keys = list(patient.parameters.__dict__.keys()) if patient else []
        self._patient = patient
        self.patient_props = self.PatientProps(patient)
        self._score = None

    def data(
        self,
        index: QModelIndex | QPersistentModelIndex,
        role: int = Qt.ItemDataRole.DisplayRole,
    ) -> SimpleTableType | dict | None:
        """Return the data for the given index and role."""
        if not index.isValid():
            return None
        match role:
            case self.NameRole:
                return translate.translate_by_key(f"k_{self._keys[index.row()]}")
            case self.ValueRole:
                if self._patient is None:
                    return None
                key = self._keys[index.row()]
                patient_parameter = self._patient.parameters.__dict__[key]
                if isinstance(patient_parameter, MaybeUnknown):
                    patient_parameter = patient_parameter.data
                table_data = get_table_data(patient_parameter)
                return to_qt_type(table_data)
            case self.TypeRole:
                if self._patient is None:
                    return None
                key = self._keys[index.row()]
                return get_cell_type(self._patient.parameters.__dict__[key]).value
            case _:
                return None

    def rowCount(self, parent: QModelIndex | QPersistentModelIndex | None = None) -> int:
        """Return the number of rows in the model."""
        return len(self._keys)

    def roleNames(self) -> dict[int, QByteArray]:
        """Return the roles used by the model."""
        roles = super().roleNames()
        roles[self.NameRole] = QByteArray(b"name")
        roles[self.ValueRole] = QByteArray(b"value")
        roles[self.TypeRole] = QByteArray(b"type")
        return roles

    def load_patient(self, patient: Patient) -> None:
        """Load the patient data into the model."""
        self.beginResetModel()
        self._keys = list(patient.parameters.__dict__.keys()) if patient else []
        self._patient = patient
        self._score = None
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

        if isinstance(field_value, (Enum, aenum.Enum)):
            field_value = field_value.value  # type: ignore
        return str(field_value)

    @Property(str, notify=dataChanged)  # type: ignore
    def name(self) -> str:
        """Qml prop for the patient's name."""
        return self.patient_props.name()  # type: ignore

    @Property(str)  # type: ignore
    def dob(self) -> str:
        """Qml prop for the patient's name."""
        _date: date = self.patient_props.dob()  # type: ignore
        return str(_date)

    @Property(bool)  # type: ignore
    def is_loaded(self) -> bool:
        """Return whether the model has patient data."""
        return self._patient is not None

    @Property(ScoreBridge, notify=dataChanged)  # type: ignore
    def score(self) -> ScoreBridge:
        """Return the score of the patient."""
        return self._score  # type: ignore

    @Slot()
    def clear_score(self) -> None:
        """Clear the score of the patient."""
        self._score = None
        self.dataChanged.emit()

    def set_props(self) -> None:
        """Set the patient properties."""
        self.patient_props = self.PatientProps(self._patient)

    @Slot(result=ScoreBridge)  # type: ignore
    def calculate_chadsvasc(self) -> ScoreBridge:
        """Calculate the CHA₂DS₂-VASc score."""
        if self._patient is None:
            raise ValueError("No patient data loaded.")

        logging.debug("Calculating CHA₂DS₂-VASc score for patient.")

        try:
            score = logic.chads_vasc(self._patient)
            logging.debug("CHA₂DS₂-VASc score calculated: %s", score)
            self._score = ScoreBridge(score)
            return self._score
        except Exception as e:
            logging.error("Error calculating CHA₂DS₂-VASc score: %s", e)
            raise

    @Slot(result=ScoreBridge)  # type: ignore
    def calculate_smart(self) -> ScoreBridge:
        """Calculate the SMART score."""
        if self._patient is None:
            raise ValueError("No patient data loaded.")

        logging.debug("Calculating SMART score for patient.")

        try:
            score = logic.smart(self._patient.get_smart_params())
            logging.debug("SMART score calculated: %s", score)
            self._score = ScoreBridge(score)
            return self._score
        except Exception as e:
            logging.error("Error calculating SMART score: %s", e)
            raise

    @Slot(int, result=ScoreBridge)  # type: ignore
    def calculate_bcnbio(self, model: int) -> ScoreBridge:
        """Calculate the CHA₂DS₂-VASc score."""
        if self._patient is None:
            raise ValueError("No patient data loaded.")

        logging.debug("Calculating BCN-BIO score for patient.")

        try:
            score = logic.bcn_bio(self._patient.get_bcn_bio_params(), model)  # type: ignore
            logging.debug("BCN-BIO score calculated: %s", score)
            self._score = ScoreBridge(score)
            return self._score
        except Exception as e:
            logging.error("Error calculating BCN-BIO score: %s", e)
            raise

    @Slot(result="QVariantList")  # type: ignore
    def get_bcn_bio_graph_data(self) -> list:
        """Get the data for the BCN-BIO graph."""
        if self._patient is None:
            raise ValueError("No patient data loaded.")

        graph_data = []
        patient_params = self._patient.get_bcn_bio_params()
        for param, (lower, upper, median) in logic._bcn_bio_parameter_limits.items():
            value = patient_params.get(param, None)
            if value is not None:
                normalized_value = (value - lower) / (upper - lower)
                normalized_median = (median - lower) / (upper - lower)
                graph_data.append(
                    {
                        "param": param,
                        "lowerValue": 0,
                        "upperValue": 1,
                        "currentValue": normalized_value,
                        "medianValue": normalized_median,
                        "actualLowerValue": lower,
                        "actualUpperValue": upper,
                        "actualCurrentValue": value,
                        "actualMedianValue": median,
                    }
                )
        return graph_data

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


class TableModel(QAbstractListModel):
    """Model Bridge to display a generic Table from a dict of values."""

    dataChanged = Signal()
    NameRole = Qt.ItemDataRole.UserRole + 1  # role to access the row name
    ValueRole = Qt.ItemDataRole.UserRole + 2  # role to access the row value
    TypeRole: int = Qt.ItemDataRole.UserRole + 3  # role to access the row type

    def __init__(self) -> None:
        super().__init__()
        self._data: dict = {}
        self._keys: list[str] = []

    def load(self, data: dict) -> None:
        """Load the data into the model."""
        self.beginResetModel()
        self._data = data
        self._keys = list(data.keys())
        self.endResetModel()
        self.dataChanged.emit()

    def data(
        self,
        index: QModelIndex | QPersistentModelIndex,
        role: int = Qt.ItemDataRole.DisplayRole,
    ) -> SimpleTableType | dict | None:
        """Return the data for the given index and role."""
        if not index.isValid():
            return None
        match role:
            case self.NameRole:
                return translate.translate_by_key(f"k_{self._keys[index.row()]}")
            case self.ValueRole:
                key = self._keys[index.row()]
                return to_qt_type(self._data[key])
            case self.TypeRole:
                key = self._keys[index.row()]
                return get_cell_type(self._data[key]).value
            case _:
                return None

    def rowCount(self, parent: QModelIndex | QPersistentModelIndex | None = None) -> int:
        """Return the number of rows in the model."""
        return len(self._keys)

    def roleNames(self) -> dict[int, QByteArray]:
        """Return the roles used by the model."""
        roles = super().roleNames()
        roles[self.NameRole] = QByteArray(b"name")
        roles[self.ValueRole] = QByteArray(b"value")
        roles[self.TypeRole] = QByteArray(b"type")
        return roles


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
        resource.ResourceManager.instance().add_resource("data/patient", resource.Resource(patient))
        patient_data_model: object | None = resource.ResourceManager.instance()[
            "data/patientDataModel"
        ]
        if patient_data_model is not None and isinstance(patient_data_model, PatientDataModel):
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
        score = logic.bcn_bio(patient.get_bcn_bio_params(), 0)
        logging.debug(f"BCN-BIO Score: {score}")


class SmartBridge(QObject):
    """The bridge for the SMART score."""

    @Slot()
    def calculateScore(self, patient: "patient.Patient") -> None:
        """Calculate the SMART score."""
        logging.debug("Calculating SMART Score")
        _patient = None  # Replace with actual patient data
        score = logic.smart(patient.get_smart_params())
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

    def rowCount(self, parent: Optional[QModelIndex | QPersistentModelIndex] = None) -> int:
        """Return the number of rows in the model."""
        return len(self._data)

    def roleNames(self) -> dict[int, QByteArray]:
        """Return the roles used by the model."""
        roles = super().roleNames()
        roles[self.LogRole] = QByteArray(b"text")
        roles[Qt.ItemDataRole.UserRole + 2] = QByteArray(b"type")
        return roles


class TranslationBridge(QObject):
    """The bridge for translating text."""

    @Slot(str, result=str)
    def tr(self, key: str) -> str:
        """Translate the text based on the key."""
        return translate.translate_text(key)

    @Slot(str, result=str)
    def key(self, key: str) -> str:
        """Return the key."""
        return translate.translate_text(f"k_{key}")

    @Slot(str, result=str)
    def phrase(self, key: str) -> str:
        """Return the phrase."""
        return translate.translate_phrase(f"{key}")
