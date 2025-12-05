"""Model classes for the GUI.

This module contains models used by the GUI to display data.
"""

import logging
from enum import Enum
from typing import Any, Callable, Optional, Union, get_origin

import aenum
from PySide6.QtCore import (
    Property,
    QAbstractListModel,
    QByteArray,
    QModelIndex,
    QObject,
    QPersistentModelIndex,
    Qt,
    QTimer,
    Signal,
    Slot,
)

from .. import logic, resource, translate, util
from ..patient import Parameters, Patient
from ..patient.medical_data.demographics import Dob
from ..util import (
    SimpleTableType,
)
from ..validators import validate_field
from .convert import dict_to_data
from .core import Bridge, _data_to_dict, _resolve_qt_type


class ScoreBridge(Bridge, QObject):
    """Bridge to expose the scores to QML."""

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
    scoreChanged = Signal()
    NameRole = Qt.ItemDataRole.UserRole + 1  # role to access the row name
    ValueRole = Qt.ItemDataRole.UserRole + 2  # role to access the row value
    TypeRole: int = Qt.ItemDataRole.UserRole + 3  # role to access the row type

    def __init__(self, patient: Patient | None = None) -> None:
        super().__init__()
        self._keys = list(patient.parameters.__dict__.keys()) if patient else []
        self._patient = patient
        self.patient_props = self.PatientProps(patient)
        self._score = None

        # Initialize autosave functionality
        self._autosave_timer = QTimer()
        self._autosave_timer.setSingleShot(True)  # Only trigger once after delay
        self._autosave_timer.timeout.connect(self._perform_autosave)
        self._last_autosave_path: str | None = None

        # Connect dataChanged signal to autosave timer
        self.dataChanged.connect(self._schedule_autosave)

        # Get config to check autosave settings
        try:
            self._config = resource.ResourceManager.instance()["data/config"]
        except (KeyError, AttributeError):
            self._config = None

    def data(
        self,
        index: QModelIndex | QPersistentModelIndex,
        role: int = Qt.ItemDataRole.DisplayRole,
    ) -> SimpleTableType | dict | None:
        """Return the data for the given index and role."""
        # pylint: disable=no-member
        if not index.isValid():
            return None

        key = self._keys[index.row()]
        match role:
            case self.NameRole:
                return f"k_{key}"
            case self.ValueRole:
                if self._patient is None:
                    return None
                patient_parameter = self._patient.parameters.__dict__[key]
                # Safely get the origin type name
                field_type = Parameters.__dataclass_fields__[key].type
                try:
                    origin_type = field_type.__name__
                except AttributeError:
                    # Handle Union types and other complex types that don't have __name__
                    origin_type = str(field_type)

                child_type = None
                if get_origin(Parameters.__dataclass_fields__[key].type) is Union:
                    child_type = util.get_optional_type(Parameters.__dataclass_fields__[key].type)
                table_data = _data_to_dict(patient_parameter, origin_type, child_type)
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
        self.dataChanged.emit()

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

    @Slot(str, dict, result=dict)  # type: ignore
    def setField(self, field: str, value: dict) -> dict:
        """Set the value of the given field, with validation."""
        if self._patient is None:
            return {"isValid": False, "errorMessage": "No patient data loaded."}
        if not hasattr(self.patient_props, field):
            return {"isValid": False, "errorMessage": f"Attribute `{field}` not found."}

        # Validate input type - value must be a dict
        if not isinstance(value, dict):
            return {"isValid": False, "errorMessage": f"Expected dict, got {type(value).__name__}."}

        try:
            field_value = dict_to_data(
                value,
                expected_type=Parameters.__dataclass_fields__[field].type,  # pylint: disable=no-member
            )  # type: ignore
        except Exception as e:
            logging.warning(f"Failed to convert value for field `{field}`: {e}")
            return {"isValid": False, "errorMessage": str(e)}
        old_value = self.patient_props.__getattribute__(field)()
        # --- Modular validation using rule-based validators ---
        is_valid = validate_field(field, field_value)
        if not is_valid:
            logging.warning("Validation failed for field `%s` with value `%s`.", field, field_value)
            # for now we will not reject invalid values
            # return {"isValid": False, "errorMessage": f"Validation failed for field '{field}'."}
        try:
            self._patient.parameters.__setattr__(field, field_value)  # type: ignore
        except Exception as e:
            logging.warning(f"Failed to set value for field '{field}': {e}")
            return {"isValid": False, "errorMessage": str(e)}
        logging.info("Set parameter `%s` from `%s` to `%s`", field, old_value, field_value)
        self.dataChanged.emit()
        return {"isValid": True, "errorMessage": ""}

    @Property(str, notify=dataChanged)  # type: ignore
    def name(self) -> str | None:
        """Qml prop for the patient's name."""
        if self._patient is not None:
            return self.patient_props.name()  # type: ignore

    @Property(str, notify=dataChanged)  # type: ignore
    def dob(self) -> str:
        """Qml prop for the patient's name."""
        _date: Dob = self.patient_props.dob()  # type: ignore # pylint: disable=no-member # gets set dynamically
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

    def _schedule_autosave(self) -> None:
        """Schedule an autosave after a delay to avoid excessive saving."""
        if not self._config or not self._config.autosave or not self._last_autosave_path:
            return

        # Restart the timer - this implements debouncing
        interval_ms = self._config.autosave_interval * 1000  # Convert seconds to milliseconds
        self._autosave_timer.start(interval_ms)

    def _perform_autosave(self) -> None:
        """Perform the actual autosave operation."""
        # TODO: Add comprehensive edge case testing for autosave robustness:
        # - Disk full scenarios, permission errors, file locking conflicts
        # - Network drive failures, path validation, recovery mechanisms
        # See AUTOSAVE_TESTING_REQUIREMENTS.md for detailed test cases
        if not self._patient or not self._last_autosave_path:
            return

        try:
            from pathlib import Path

            from .. import file

            # Use the save file manager for autosave
            save_manager = file.get_save_file_manager()

            # Set config data if available
            if self._config:
                save_manager.set_config_data(self._config)

            # Perform autosave
            path = Path(self._last_autosave_path)
            result = save_manager.save_to_file(self._patient, path)

            if result:
                logging.info(f"Autosaved patient data to {path}")
            else:
                logging.warning(f"Autosave failed for {path}")

        except Exception as e:
            logging.error(f"Autosave error: {e}")

    @Slot(str)
    def set_autosave_path(self, path: str) -> None:
        """Set the path for autosave operations."""
        self._last_autosave_path = path
        logging.debug(f"Autosave path set to: {path}")

    @Slot(bool)
    def enable_autosave(self, enabled: bool) -> None:
        """Enable or disable autosave functionality."""
        if self._config:
            self._config.autosave = enabled
            if not enabled:
                self._autosave_timer.stop()
            logging.info(f"Autosave {'enabled' if enabled else 'disabled'}")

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

    @Slot(result="QVariant")  # type: ignore
    def get_patient(self) -> dict:
        """Get the current patient data as a dictionary for QML access."""
        if self._patient is None:
            return {}

        # Convert patient to a dictionary format suitable for QML
        patient_dict = {
            "name": self._patient.name,
            "age": self._patient.age(),
        }

        # Add basic parameters that are commonly needed
        if self._patient.parameters:
            patient_dict.update(
                {
                    "sex": getattr(
                        self._patient.parameters.sex, "value", self._patient.parameters.sex
                    ),
                    "dob": str(self._patient.parameters.dob)
                    if self._patient.parameters.dob
                    else "",
                    "height": self._patient.parameters.height,
                    "weight": self._patient.parameters.weight,
                    "bmi": self._patient.parameters.bmi,
                }
            )

        return patient_dict

    @Slot(str, result="QVariant")  # type: ignore
    def get_score_parameters(self, score_name: str) -> dict:
        """Return patient-derived parameters for the requested score."""
        if self._patient is None:
            return {}

        score_key = score_name.lower()
        params: dict[str, Any] | None = None

        resolvers: list[tuple[bool, Callable[[], dict[str, Any]]]] = [
            (
                "abc" in score_key and "stroke" in score_key,
                self._patient.get_abc_af_stroke_params,
            ),
            (
                "abc" in score_key and "bleed" in score_key,
                self._patient.get_abc_af_bleeding_params,
            ),
            ("bcn" in score_key, self._patient.get_bcn_bio_params),
            ("chads" in score_key, self._patient.get_chads_vasc_params),
            (
                "has" in score_key or "bled" in score_key,
                self._patient.get_has_bled_params,
            ),
            (
                "smart" in score_key and "reach" in score_key,
                self._patient.get_smart_reach_params,
            ),
            (
                "smart" in score_key and "reach" not in score_key,
                self._patient.get_smart_params,
            ),
        ]

        for condition, getter in resolvers:
            if condition:
                params = getter()
                break

        if params is None:
            return {}

        normalized: dict[str, Any] = {}
        for key, value in params.items():
            if isinstance(value, bool):
                normalized[key] = int(value)
            elif value is None:
                normalized[key] = 0
            else:
                normalized[key] = value

        return normalized

    @Slot(list, result="QVariantList")  # type: ignore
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
            limits[key] = clinical_data[key] if key in clinical_data else {}

        graph_data = []
        for key, lim in limits.items():
            if key == "age":
                value = self._patient.age()
            else:
                value = self._patient.translate_parameter(key)
            if value is not None:
                lower = lim.get("min")
                upper = lim.get("max")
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
                raw_data = self._data[key]

                if raw_data is None:
                    return None
                # Safely get the origin type name
                field_type = _resolve_qt_type(raw_data)
                try:
                    origin_type = field_type.__name__
                except AttributeError:
                    # Handle Union types and other complex types that don't have __name__
                    origin_type = str(field_type)

                child_type = None
                if get_origin(field_type) is Union:
                    child_type = util.get_optional_type(field_type)
                table_data = _data_to_dict(raw_data, origin_type, child_type)
                return table_data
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


# Add TableRowBridge if needed for compatibility
class TableRowBridge(Bridge, QObject):
    """Bridge for individual table rows."""

    def __init__(self) -> None:
        super().__init__()
