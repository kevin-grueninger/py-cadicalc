"""The GUI components of the program."""

import logging
import sys
from datetime import date, datetime
from enum import Enum
from pathlib import Path
from types import NoneType
from typing import Any, Optional, Type, Union, get_args, get_origin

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
from .country import Region
from .medical_data import (
    Dob,
)
from .patient import Patient
from .util import (
    AsDict,
    SimpleTableType,
    resolve_type,
)

# package root dir of cadicalc
# we ignore the type here because we know that the module is always imported from the package
_GUI_RESOURCE_ROOT = Path(sys.modules["cadicalc"].__file__).parent.parent / "resources" / "gui"  # type: ignore


class Bridge:
    pass


def _resolve_qt_type(data: Any) -> str:  # noqa: ANN401
    """Resolve the name of the data's class to be referenced in the QML."""
    return data.__class__.__name__


def _handle_enum(data: Union[Enum, aenum.Enum]) -> dict[str, Any]:  # type: ignore # trust me
    """Handle Enum and aenum.Enum types."""
    if isinstance(data, Region):

        def _replace(v: str) -> str:
            return v.replace("_", " ")

        variants = [_replace(v) for v in util.get_enum_values(data)]
        return {
            "value": _replace(data.value),
            "qt_type": "Enum",
            "variants": variants,
        }

    return {
        "value": data.value,
        "qt_type": "Enum",
        "variants": util.get_enum_values(data),
    }


def _handle_date(data: Union[date, Dob]) -> dict[str, Any]:
    """Handle date and Dob types."""
    if isinstance(data, Dob):
        date_value = data.date_of_birth
    else:
        date_value = data

    return {
        "value": {"day": date_value.day, "month": date_value.month, "year": date_value.year},
        "qt_type": "date",
    }


def _handle_dict(data: dict, origin: str) -> dict[str, Any]:
    """Handle dictionary types."""
    as_dict: dict[str, Any] = {"dict": {}}

    for key, value in data.items():
        child_type = NoneType
        if hasattr(data.__class__, "__annotations__"):
            annotation = data.__class__.__annotations__.get(key)
            if annotation and get_origin(annotation) is Union:
                child_type = get_args(annotation)[0]
            elif annotation:
                child_type = annotation

        as_dict["dict"][key] = _data_to_dict(value, f"dict.{type(value)}", child_type)

    as_dict["qt_type"] = "dict"
    assert origin and isinstance(origin, str), "Origin must be a non empty string."
    as_dict["origin"] = origin
    return as_dict


def _handle_as_dict(data: AsDict, origin: str) -> dict[str, Any]:
    """Handle AsDict types."""
    dict_copy = data.as_dict().copy()
    as_dict: dict[str, Any] = {"dict": {}}
    qt_type = _resolve_qt_type(data)

    for key, value in dict_copy.items():
        annotation = data.__class__.__annotations__[key]
        child_type = get_args(annotation)[0] if get_origin(annotation) is Union else annotation
        as_dict["dict"][key] = _data_to_dict(value, f"{origin}.{key}", child_type)

    as_dict["qt_type"] = qt_type
    assert origin and isinstance(origin, str), "Origin must be a non empty string."
    as_dict["origin"] = origin
    return as_dict


def _data_to_dict(data: Any, origin: str, child_type: Type | None = None) -> dict[str, Any]:  # noqa: ANN401
    """Convert the data to a dict.

    This function converts various data types to a dictionary format suitable for Qt.

    Args:
        data: The data to convert
        origin: The origin/label of the data to find validators
        child_type: The type of the data if data is None

    Returns:
        A dictionary representation of the data
    """
    # Handle None values first
    if data is None:
        if child_type is not None:
            return {"value": None, origin: origin, "qt_type": resolve_type(child_type)}
        return {"value": None, "qt_type": "NoneType"}

    # Handle enums
    if isinstance(data, (Enum, aenum.Enum)):
        return _handle_enum(data)

    # Handle date types
    if isinstance(data, (date, Dob)):
        return _handle_date(data)

    # Handle dictionaries
    if isinstance(data, dict):
        return _handle_dict(data, origin)

    # Handle AsDict objects
    if isinstance(data, AsDict):
        return _handle_as_dict(data, origin)

    # Handle primitive types
    if isinstance(data, (int, float, str, bool, datetime)):
        return {"value": data, "qt_type": _resolve_qt_type(data), "origin": origin}

    # Handle lists
    if isinstance(data, list):
        return {
            "value": [_data_to_dict(d, origin=f"list.{_resolve_qt_type(d)}") for d in data],
            "qt_type": "list",
        }

    # If we get here, we don't know how to handle this type
    err = f"Invalid data type for table: {type(data)}"
    logging.error(err)
    raise ValueError(err)


def _datetime_to_qt(date: datetime) -> QDateTime:
    return QDateTime(
        QDate(date.year, date.month, date.day),
        QTime(date.hour, date.minute, date.second, date.microsecond // 1000),
    )


class ScoreBridge(Bridge, QObject):
    def __init__(self, score: logic.Score) -> None:
        super().__init__()
        self._score: logic.Score = score

    @Property(int, constant=True)  # type: ignore
    def score(self) -> int:
        return int(self._score.score)

    @Property(str, constant=True)  # type: ignore
    def grade(self) -> str:
        return self._score.grade.name

    def __str__(self) -> str:
        return super().__str__()


class PatientDataModel(Bridge, QAbstractListModel):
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

        key = self._keys[index.row()]
        match role:
            case self.NameRole:
                return translate.translate_by_key(f"k_{key}")
            case self.ValueRole:
                if self._patient is None:
                    return None
                patient_parameter = self._patient.parameters.__dict__[key]
                table_data = _data_to_dict(patient_parameter, key)
                return table_data
            case self.TypeRole:
                if self._patient is None:
                    return None
                return _resolve_qt_type(key)
            case _x:
                logging.debug("Invalid role: %s", _x)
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

    @Property(str, notify=dataChanged)  # type: ignore
    def dob(self) -> str:
        """Qml prop for the patient's name."""
        _date: date = self.patient_props.dob()  # type: ignore
        return str(_date)

    @Property(bool, notify=patientLoaded)  # type: ignore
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
            score = logic.chads_vasc(self._patient.get_chads_vasc_params())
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

    @Slot(result="QVariantList")  # type: ignore
    def get_smart_graph_data(self) -> list:
        """Get the data for the SMART graph."""
        if self._patient is None:
            raise ValueError("No patient data loaded.")

        graph_data = []
        patient_params = self._patient.get_smart_params()
        for param, (lower, upper, median) in logic._smart_parameter_limits.items():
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

    @Slot(list, result=dict)  # type: ignore
    def get_graph_data(self, keys: list[str]) -> list[dict]:
        """Map the keys to the graph data."""
        if self._patient is None:
            raise ValueError("No patient data loaded.")

        with resource.ResourceManager.instance() as rm:
            clinical_data: dict = rm["data/clinical_data"]  # type: ignore
            if clinical_data is None:
                raise ValueError("No clinical data loaded.")
        limits = {}
        for key in keys:
            if (k := util.parameter_to_key_map(key, "clinical_data")) is None:
                limits[key] = {}
            else:
                limits[key] = clinical_data[k]

        graph_data = []
        for key, lim in limits.items():
            if key == "age":
                value = self._patient.age()
            else:
                value = getattr(self._patient.parameters, key)
            if value is not None:
                lower = lim.get("lower")
                upper = lim.get("upper")
                median = lim.get("median")
                graph_data.append(
                    {
                        "param": key,
                        "lowerValue": 0,
                        "upperValue": 1,
                        "currentValue": value,
                        "medianValue": median,
                        "actualLowerValue": lower,
                        "actualUpperValue": upper,
                        "actualCurrentValue": value,
                        "actualMedianValue": median,
                    }
                )
        return graph_data

    def reset(self) -> None:
        """Reset the model."""
        self.beginResetModel()
        self._keys = []
        self._patient = None
        self._score = None
        self.patient_props = None
        self.endResetModel()

        self.dataChanged.emit()
        self.patientLoaded.emit()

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


class TableModel(Bridge, QAbstractListModel):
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

    @Slot(str, result=str)  # type: ignore
    def load_resource(self, resource_name: str) -> None:
        """Load a resource from the resource manager."""
        resource_data = resource.ResourceManager.instance()[resource_name]
        if resource_data is None:
            return
        assert isinstance(resource_data, dict), "Resource must be a dict."
        self.load(resource_data)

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
                return _data_to_dict(self._data[key], key)
            case self.TypeRole:
                key = self._keys[index.row()]
                return _resolve_qt_type(self._data[key])
            case _:
                return None

    @Slot(result=bool)  # type: ignore
    def hasData(self) -> bool:
        """Check if the model has data."""
        return len(self._data) > 0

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


class MainBridge(Bridge, QObject):
    """The main window of the program."""

    @Slot()
    def open_file_dialog(self) -> None:
        """Open the file dialog."""
        logging.debug("Open file dialog")

    @Slot(QUrl)  # type: ignore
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

    @Slot(QUrl)  # type: ignore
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

        patient_data_model: object | None = resource.ResourceManager.instance()[
            "data/patientDataModel"
        ]
        if patient_data_model is not None and isinstance(patient_data_model, PatientDataModel):
            patient_data_model.reset()

    @Slot()
    def print_file(self) -> None:
        """Print the file using the system's print dialog."""
        logging.debug("Print file")

    @Slot()
    def exit(self) -> None:
        """Clean up and exit the program."""
        logging.debug("Exit")

    @Slot(result="QVariantList")  # type: ignore
    def get_rules_text(self) -> list[str]:
        """Return the rules as text list."""
        with resource.ResourceManager.instance() as rm:
            rules = rm["data/rules"]
            if rules is None:
                return []
            assert isinstance(rules, list), "Rules must be a list."
            return [
                {
                    "identifier": translate.translate_text(f"k_{rule.ident}"),
                    "expression": rule.expr.human_readable(
                        translator=lambda s: translate.translate_text(f"k_{s!s}")
                    ),
                }
                for rule in rules
            ]  # type: ignore

    @Slot(result="QVariantList")  # type: ignore
    def get_bcn_bio_keys(self) -> list[str]:
        return util.get_bcn_bio_keys()

    @Slot(result="QVariantList")  # type: ignore
    def get_hazard_ratio_keys(self) -> list[str]:
        return util.get_hazard_ratio_keys()

    @Slot(result="QVariantList")  # type: ignore
    def get_clinical_data_keys(self) -> list[str]:
        return util.get_clinical_data_keys()

    @Slot(result="QVariantList")  # type: ignore
    def get_chads_vasc_keys(self) -> list[str]:
        return util.get_chads_vasc_keys()

    @Slot(result="QVariantList")  # type: ignore
    def get_smart_keys(self) -> list[str]:
        return util.get_smart_keys()

    @Slot(result="QVariantList")  # type: ignore
    def get_patient_keys(self) -> list[str]:
        keys = list(parameters.Parameters.__dataclass_fields__.keys())
        keys.remove("dob")
        keys.append("age")
        return keys


class TopbarBridge(Bridge, QObject):
    """The programs header containing the menu bar and status displays."""

    @Slot()
    def open_profile(self) -> None:
        """Open the profile of the patient."""
        logging.debug("Open profile")


class ChadsVascBridge(Bridge, QObject):
    """The bridge for the CHA₂DS₂-VASc score."""

    @Slot(patient.Patient)  # type: ignore
    def calculateScore(self, patient: "patient.Patient") -> None:
        """Calculate the CHA₂DS₂-VASc score."""
        logging.debug("Calculating CHA₂DS₂-VASc Score")

        score = logic.chads_vasc(patient.get_chads_vasc_params())
        logging.debug(f"CHA₂DS₂-VASc Score: {score}")


class BcnBioBridge(Bridge, QObject):
    """The bridge for the BCN-BIO score."""

    @Slot(patient.Patient)  # type: ignore
    def calculateScore(self, patient: "patient.Patient") -> None:
        """Calculate the BCN-BIO score."""
        logging.debug("Calculating BCN-BIO Score")
        _patient = None  # Replace with actual patient data
        score = logic.bcn_bio(patient.get_bcn_bio_params(), 1)
        logging.debug(f"BCN-BIO Score: {score}")


class SmartBridge(Bridge, QObject):
    """The bridge for the SMART score."""

    @Slot(patient.Patient)  # type: ignore
    def calculateScore(self, patient: "patient.Patient") -> None:
        """Calculate the SMART score."""
        logging.debug("Calculating SMART Score")
        _patient = None  # Replace with actual patient data
        score = logic.smart(patient.get_smart_params())
        logging.debug(f"SMART Score: {score}")


class Smart2Bridge(Bridge, QObject):
    """The bridge for the SMART-2 score."""

    @Slot(patient.Patient)  # type: ignore
    def calculateScore(self, patient: "patient.Patient") -> None:
        """Calculate the SMART-2 score."""
        logging.debug("Calculating SMART-2 Score")
        _patient = None  # Replace with actual patient data
        score = logic.smart2(patient)
        logging.debug(f"SMART-2 Score: {score}")


class CreatePatientBridge(Bridge, QObject):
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


class ValidatorBridge(Bridge, QObject):
    """The bridge for validating text input based on data type."""

    @Slot(str, str, result=bool)  # type: ignore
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


class LogModel(Bridge, QAbstractListModel):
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


class TranslationBridge(Bridge, QObject):
    """The bridge for translating text."""

    languageChanged = Signal()

    def __init__(
        self, /, parent: QObject | NoneType = None, *, objectName: Optional[str] = None
    ) -> NoneType:
        super().__init__(parent, objectName=objectName)

    @Slot(str, result=str)  # type: ignore
    def tr(self, key: str) -> str:  # type: ignore
        """Translate the text based on the key."""
        return translate.translate_text(key)

    @Slot(str, result=str)  # type: ignore
    def key(self, key: str) -> str:
        """Return the key."""
        return translate.translate_text(f"k_{key}")

    @Slot(str, result=str)  # type: ignore
    def phrase(self, key: str) -> str:
        """Return the phrase."""
        return translate.translate_phrase(f"{key}")

    @Slot(str, result=str)  # type: ignore
    def tooltip(self, key: str) -> str:
        """Return the tooltip."""
        return translate.translate_tooltip(f"{key}")

    @Slot(str)  # type: ignore
    def setLanguage(self, language: str) -> None:
        """Set the language of the program."""
        with translate.TranslationTable.instance() as tt:
            if language not in translate.get_available_languages():
                raise ValueError(f"Language `{language}` not available.")
            tt.language = translate.Language(language)
        self.languageChanged.emit()
        logging.debug("Language set to %s", tt.language)

    @Slot(result=str)  # type: ignore
    def getLanguage(self) -> str:
        """Return the language of the program."""
        with translate.TranslationTable.instance() as tt:
            return tt.language.value

    @Slot(result=list)  # type: ignore
    def getLanguages(self) -> list:
        """Return the available languages."""
        return translate.get_available_languages()  # type: ignore

    @Slot(result=str)  # type: ignore
    def getLocale(self) -> str:
        """Convert the language string to have the correct format for qml."""
        with translate.TranslationTable.instance() as tt:
            return str(tt.language.value).replace("_", "-")

    @Slot(result="QStringList")  # type: ignore
    def getMonths(self) -> list:
        """Return the months in the current language."""
        with translate.TranslationTable.instance() as tt:
            return [tt.search_key(f"k_month_{i}") for i in range(1, 13)]
