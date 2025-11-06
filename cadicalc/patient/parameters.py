"""Data class for storing a patient's medical data parameters."""

import inspect
import logging
import typing
from dataclasses import dataclass
from datetime import date
from enum import Enum
from numbers import Number
from typing import Any, Optional, Type, Union

import tomlkit
import tomlkit.toml_document

from .. import country, util
from .medical_data import (
    AntiplateletTherapy,
    BloodPressure,
    Cholesterol,
    Diuretics,
    Dob,
    EmbolicVascularOcclusion,
    Ethnicity,
    HeartInsufficiency,
    Height,
    Sex,
    SmokingStatus,
    Statins,
    Weight,
)


_BOOL_TRUE_VALUES = {"true", "1", "yes", "y", "t", "on"}
_BOOL_FALSE_VALUES = {"false", "0", "no", "n", "f", "off"}
_OPTIONAL_NONE_VALUES = {"", "unknown", "none"}


@dataclass
class Parameters:
    """Class for handling parameters from a CSV file.

    The Attributes are the parameters that are used to calculate the risk of a patient.
    These get validated post initialization.
    """

    dob: Dob
    sex: Sex
    # The region the patient lives in
    region: country.Region
    # Height in cm
    height: Height
    # Weight in kg
    weight: Weight
    # Body mass index in kg/m^2
    # calculated from weight and height
    # the lowest range is 10, the highest is 200
    # a value below 10 is considered incompatible with life
    # the highest value recorded is 186, we add a bit of a buffer
    # for new record attempts
    bmi: int

    ethnicity: Optional[Ethnicity]
    smoking_status: SmokingStatus
    arterial_hypertension: Optional[bool]
    blood_pressure: BloodPressure
    diabetes_mellitus: Optional[bool]
    alcohol_consumption: Optional[bool]
    # Months since the first cardio-vascular event
    time_since_first_event: int  # months since
    coronary_heart_disease: Optional[bool]
    myokardial_infarction: Optional[bool]
    heart_insufficiency: Optional[HeartInsufficiency]
    lvef: int  # in percent
    atrial_fibrillation: Optional[bool]
    pavk: Optional[bool]
    embolic_vascular_occlusion: Optional[EmbolicVascularOcclusion]
    # has a stroke occured
    stroke: Optional[bool]
    tia: Optional[bool]
    cerebral_hemorrhage: Optional[bool]
    aortic_plaques: Optional[bool]
    abdominal_aortic_aneurysm: Optional[bool]
    pulmonary_embolism: Optional[bool]
    previous_bleeding: Optional[bool]  # or tendency to bleed
    chronic_kidney_insufficiency: Optional[bool]
    chronic_lung_disease: Optional[bool]
    chronic_liver_disease: Optional[bool]
    cardiac_device_implantation: Optional[bool]
    antiplatelet_therapy: AntiplateletTherapy
    ace_inhibitor: util.Drug
    angiotensin_receptor_blocker: util.Drug
    mineralocorticoid_receptor_antagonist: util.Drug
    sacubitril_valsartan: util.Drug
    sglt_inhibitor: util.Drug
    beta_blocker: util.Drug
    diuretics: Diuretics
    calcium_channel_blocker: util.Drug
    statins: Optional[Statins]
    ezetimibe: int  # in mg/d
    pcsk9_inhibitor: util.Drug
    sodium: int  # in mmol/l
    creatinine: int  # in µmol/L, mg/dl
    egfr: int  # mL/min/1,73m2
    cystatin_c: int  #  (replacement for GDF-15), [mg/L]
    gdf_15: int  # ng/L
    total_bilirubin: int  # mg/dL
    alt: int  # U/L
    ast: int  # U/L
    troponin_t_hs_ctnt: int  # pg/mL
    nt_probnp: int  # ng/L
    st2: int  # ng/mL
    hs_crp: int  # mg/dL
    cholesterol: Cholesterol
    hemoglobin: int  # g/dL

    def __str__(self) -> str:
        """Return the parameters as a string."""
        return "\n".join(
            # pylint: disable=no-member
            [f"{key} = {value}" for key, value in self.__dataclass_fields__.items()]
        )

    def as_string(self) -> str:
        """Return the parameters as a string for Toml Serialization."""
        return str(self)

    @staticmethod
    def _extract_union_types(t: Type) -> tuple[Type, ...]:
        """Extract union types from a type annotation."""
        origin: Type
        if (origin := typing.get_origin(t)) is not None:  # type: ignore
            if origin == Union:
                return t.__args__
        return (t,)

    @staticmethod
    def _handle_exact_match(field_type: Type, value: Any) -> bool:  # noqa: ANN401
        """Check if the value's type exactly matches the field type."""
        return value.__class__ is field_type or (
            hasattr(field_type, "__supertype__") and isinstance(value, field_type.__supertype__)
        )

    @staticmethod
    def _handle_optional(field_type: Type) -> bool:
        """Check if the field type is Optional."""
        return util.get_optional_type(field_type) is not None

    @staticmethod
    def _handle_constructible(field_type: Type, value: Any) -> bool:  # noqa: ANN401
        """Check if the value can be constructed from the field type."""
        return any(
            isinstance(value, Parameters._extract_union_types(t.__class__))
            for t in typing.get_args(field_type) or (field_type,)
        )

    @staticmethod
    def _resolve_newtype(field_type: type) -> type:
        """Recursively resolve NewType wrappers to their underlying type."""
        while hasattr(field_type, "__supertype__"):
            field_type = field_type.__supertype__
        return field_type

    @staticmethod
    def _parse_field_toml(
        field_name: str,
        field_type: type,
        value: Any,  # noqa: ANN401
        parameters: dict,
    ) -> None:
        """Parse a field from a TOML dictionary."""
        try:
            # 1. Handle Optional wrapper:
            optional_inner_type = util.get_optional_type(field_type)
            if optional_inner_type is not None:
                if util.is_none_token(value):
                    parameters[field_name] = None
                elif optional_inner_type is bool:
                    try:
                        parameters[field_name] = util.coerce_tri_state_bool(value)
                    except ValueError as bool_error:
                        logging.warning(
                            "Falling back to 'unknown' for optional boolean field %s: %s",
                            field_name,
                            bool_error,
                        )
                        parameters[field_name] = None
                else:
                    temp_params = {}
                    Parameters._parse_field_toml(
                        field_name, optional_inner_type, value, temp_params
                    )
                    parameters[field_name] = temp_params.get(field_name)
                return

            # For non-Optional types from here:
            effective_type = Parameters._resolve_newtype(field_type)

            if effective_type is bool:
                try:
                    bool_value = util.coerce_tri_state_bool(value)
                except ValueError as bool_error:
                    raise ValueError(
                        f"Cannot interpret field '{field_name}' as boolean: {value!r}"
                    ) from bool_error
                if bool_value is None:
                    raise ValueError(
                        f"Field '{field_name}' requires a definite boolean, got {value!r}"
                    )
                parameters[field_name] = bool_value
                return

            # 2. If value is already an instance of the effective_type
            if isinstance(value, effective_type):
                parameters[field_name] = value
                return

            # 3. Attempt from_toml on effective_type
            if hasattr(effective_type, "from_toml") and callable(effective_type.from_toml):
                parameters[field_name] = effective_type.from_toml(value)
                return

            # 4. Handle Enums using effective_type
            if inspect.isclass(effective_type) and issubclass(effective_type, Enum):
                try:
                    parameters[field_name] = effective_type(value)  # Try by value
                except ValueError:
                    if (
                        isinstance(value, str) and value in effective_type.__members__
                    ):  # Try by name
                        parameters[field_name] = effective_type[value]
                    else:
                        # Add original value to error for clarity
                        raise ValueError(
                            f"Cannot convert '{value!r}' to Enum {effective_type.__name__}"
                        )
                return

            # 5. Handle construction from dict for dataclass-like types using effective_type
            if (
                isinstance(value, dict)
                and inspect.isclass(effective_type)
                and hasattr(effective_type, "__init__")
            ):
                try:
                    parameters[field_name] = effective_type(**value)
                    return
                except (
                    TypeError
                ):  # If **kwargs fails, try single dict argument if constructor allows
                    try:
                        sig = inspect.signature(effective_type.__init__)
                        if len(sig.parameters) == 2:  # __init__(self, arg)
                            parameters[field_name] = effective_type(value)
                            return
                    except (TypeError, ValueError) as e_single_arg:
                        logging.debug(
                            f"Constructing {effective_type.__name__} with single dict arg failed: {e_single_arg}"
                        )
                    # If both attempts fail for dict, let it fall through or raise specific error
                    # For now, falling through might allow other rules or lead to a more generic error.

            # 6. Basic type conversion (int, str, float, bool) using effective_type
            if effective_type in (int, float, str, bool) and not isinstance(value, effective_type):
                parameters[field_name] = effective_type(value)
                return

            # 7. General single-argument constructor for effective_type (if not dict and not basic type already handled)
            if not isinstance(value, dict) and effective_type not in (int, float, str, bool):
                if hasattr(effective_type, "__init__"):  # Ensure it's a class with __init__
                    try:
                        sig = inspect.signature(effective_type.__init__)
                        if len(sig.parameters) == 2:  # __init__(self, arg)
                            parameters[field_name] = effective_type(value)
                            return
                    except (TypeError, ValueError, AttributeError) as e_direct_constr:
                        logging.debug(
                            f"Direct construction {effective_type.__name__}({value!r}) failed: {e_direct_constr}"
                        )

            # 8. If no rule matched and value was not None (and field still not in parameters):
            if value is not None and field_name not in parameters:
                logging.error(
                    f"Field '{field_name}' (type {field_type.__name__}, effective {effective_type.__name__}) "
                    f"could not be parsed from value '{value!r}' of type {type(value).__name__} using available rules."
                )
            # If value is None for a required field, parameters[field_name] remains unset.
            # The loop at the end of from_toml will set it to None, and Parameters(**parameters) will fail. This is intended.

        except Exception as e:
            current_effective_type_name = (
                effective_type.__name__ if "effective_type" in locals() else field_type.__name__
            )
            detailed_error_msg = (
                f"Error parsing field '{field_name}' (declared type {field_type.__name__}, "
                f"attempted with type {current_effective_type_name}) "
                f"from value '{value!r}' (type {type(value).__name__}): {e!s}"
            )
            logging.error(detailed_error_msg)
            # Preserve original exception type if it's ValueError, otherwise wrap in new ValueError
            if isinstance(e, ValueError):
                e.args = (detailed_error_msg,) + tuple(
                    arg for arg in e.args[1:] if isinstance(arg, str)
                )
                raise
            raise ValueError(detailed_error_msg) from e

    @staticmethod
    def from_toml(toml_data: dict[str, Any]) -> "Parameters":
        """Create a Parameters instance from a TOML dictionary.

        Args:
            toml_data: The TOML data to parse into a Parameters object

        Returns:
            A Parameters instance

        Raises:
            ValueError: If there is an error parsing the TOML data
        """
        parameters: dict[str, Any] = {}

        for field in Parameters.__dataclass_fields__.values():  # pylint: disable=no-member # false positive
            field_name = field.name
            field_type = field.type
            value = toml_data.get(field_name)

            # Special check for AntiplateletTherapy and Diuretics to ensure the correct data is used
            if field_name == "antiplatelet_therapy" and value:
                # Validate it contains AntiplateletTherapy fields
                required_fields = [
                    "aspirin_plus_dual_antiplatelet",
                    "aspirin_plus_low_dose_doac",
                    "aspirin",
                    "marcumar_falithrom",
                ]
                missing_fields = [f for f in required_fields if f not in value]
                if missing_fields:
                    error_msg = (
                        f"Field 'antiplatelet_therapy' is missing required subfields: "
                        f"{', '.join(missing_fields)}. Check if the correct data structure "
                        f"is being used."
                    )
                    logging.error(error_msg)
                    raise ValueError(error_msg)

            if field_name == "diuretics" and value:
                # Validate it contains Diuretics fields
                required_fields = [
                    "loop_diuretics",
                    "torasemide",
                    "furosemide",
                    "thiazide_diuretics",
                ]
                missing_fields = [f for f in required_fields if f not in value]
                if missing_fields:
                    error_msg = (
                        f"Field 'diuretics' is missing required subfields: "
                        f"{', '.join(missing_fields)}. Check if the correct data structure "
                        f"is being used."
                    )
                    logging.error(error_msg)
                    raise ValueError(error_msg)

            if field_type.__name__ == "Optional":
                if util.is_none_token(value):
                    value = None

            try:
                Parameters._parse_field_toml(field_name, field_type, value, parameters)
            except ValueError as e_val:  # Catch specific ValueError from _parse_field_toml
                # _parse_field_toml is expected to raise a ValueError that already includes field_name and type.
                # Log with context and re-raise the already well-formatted ValueError.
                logging.error(f"Validation failed for field '{field_name}' in TOML data: {e_val!s}")
                raise  # Re-raise e_val
            except Exception as e_other:  # Catch other unexpected errors during parsing
                error_msg = (
                    f"Unexpected error parsing field '{field_name}' from TOML data: {e_other!s}"
                )
                logging.error(error_msg)
                raise ValueError(error_msg) from e_other

        plist = Parameters.__dataclass_fields__.keys()  # pylint: disable=no-member # false positive

        # check all missing fields
        # if they are optional, they will be set to None
        for field in plist:
            if field not in parameters:
                parameters[field] = None

        if any((x not in parameters for x in plist)):
            logging.error(
                msg := "Some fields are not in the dataclass fields: {}".format(
                    ", ".join(set(plist) - set(parameters.keys()))
                ),
            )
            raise ValueError(msg)

        try:
            ret = Parameters(**parameters)
            # now run the validators
            # TODO implement validators from global store
            return ret
        except Exception as e:
            error_msg = f"Error creating Parameters object: {e!s}"
            logging.error(error_msg)
            raise ValueError(error_msg) from e

    def as_toml(self) -> dict[str, util.TomlType]:
        """Return the parameters as a TOML dictionary."""
        doc = tomlkit.toml_document.TOMLDocument()
        for key, value in self.__dict__.items():
            # Sanitize QVariant contamination before processing
            sanitized_value = _sanitize_qvariant_value(value)
            field_info = self.__dataclass_fields__[key]  # pylint: disable=no-member
            field_type = field_info.type
            optional_inner_type = util.get_optional_type(field_type)

            if field_type is bool or util.get_optional_type(field_type) is bool:
                doc.add(key, util.serialize_tri_state_bool(sanitized_value))
                continue

            if sanitized_value is None:
                if optional_inner_type is not None:
                    doc.add(key, util.serialize_tri_state_bool(None))
                else:
                    doc.add(key, tomlkit.item(None))
                continue

            # Special handling for Dob/Date: always serialize as tomlkit.date
            if (
                key == "dob"
                and hasattr(sanitized_value, "as_toml")
                and callable(sanitized_value.as_toml)
            ):
                # Parse the string to a tomlkit date
                doc.add(key, tomlkit.date(sanitized_value.as_toml()))
            elif isinstance(sanitized_value, util.tomlconvertible):
                doc.add(key, tomlkit.item(sanitized_value))
            elif hasattr(sanitized_value, "as_toml") and callable(sanitized_value.as_toml):
                toml_value = sanitized_value.as_toml()
                assert isinstance(toml_value, util.tomlconvertible), "Value must be a toml item"
                doc.add(key, tomlkit.item(toml_value))
            else:
                logging.warning(
                    "Value `%s` of field `%s` not supported, trying to add as string",
                    sanitized_value,
                    key,
                )
                doc.add(key, tomlkit.item(str(sanitized_value)))

        return dict(doc.items())

    def as_value_dict(self) -> dict[str, Any]:
        """Return the parameters as a dictionary of values."""
        return dict(self.__dict__.items())

    def from_address(self, address: str) -> Any:
        """Get parameter by dot delimited address."""
        parts = address.split(".")
        current = getattr(self, parts[0], None)
        if current is None:
            raise AttributeError(f"Parameter '{parts[0]}' not found in Parameters.")

        for part in parts[1:]:
            if hasattr(current, part):
                current = getattr(current, part)
            else:
                raise AttributeError(f"Parameter '{part}' not found in '{parts[0]}'.")
        return current


def _sanitize_qvariant_value(value: Any) -> Any:
    """Sanitize QVariant-like objects by extracting their actual values.

    Handles structures like:
    - {"value": 180, "qt_type": "int"} -> 180
    - {"value": 75.5, "qt_type": "double"} -> 75.5
    - Normal values pass through unchanged
    """
    if isinstance(value, dict):
        return _sanitize_qvariant_dict(value)
    elif isinstance(value, (list, tuple)):
        return _sanitize_qvariant_sequence(value)
    else:
        # Normal values pass through unchanged
        return value


def _sanitize_qvariant_dict(value: dict) -> dict | int | float | str | bool:
    """Sanitize a dictionary that might be a QVariant-like structure."""
    # Check for simple QVariant-like structure
    if "value" in value and "qt_type" in value and len(value) == 2:
        return _convert_qvariant_by_type(value["value"], value["qt_type"])

    # Check for nested QVariant contamination in complex dicts
    sanitized_dict = {}
    has_contamination = False
    for k, v in value.items():
        # Skip qt_type keys entirely - they're metadata that shouldn't be serialized
        if k == "qt_type":
            has_contamination = True
            continue

        sanitized_v = _sanitize_qvariant_value(v)
        if sanitized_v != v:
            has_contamination = True
        sanitized_dict[k] = sanitized_v

    return sanitized_dict if has_contamination else value


def _sanitize_qvariant_sequence(value: list | tuple) -> list | tuple:
    """Sanitize a list or tuple that might contain QVariant objects."""
    sanitized_list = []
    has_contamination = False
    for item in value:
        sanitized_item = _sanitize_qvariant_value(item)
        if sanitized_item != item:
            has_contamination = True
        sanitized_list.append(sanitized_item)

    return sanitized_list if has_contamination else value


def _convert_qvariant_by_type(
    actual_value: int | float | str | bool, qt_type: str
) -> int | float | str | bool:
    """Convert a QVariant value based on its qt_type."""
    try:
        if qt_type == "int":
            return int(actual_value)
        elif qt_type in ("double", "float"):
            return float(actual_value)
        elif qt_type in ("string", "str"):
            return str(actual_value)
        elif qt_type in ("bool", "Boolean"):
            return _convert_to_bool(actual_value)
        else:
            # Unknown qt_type, return the value as-is
            return actual_value
    except (ValueError, TypeError):
        logging.warning(f"Could not convert QVariant value {actual_value} to {qt_type}")
        return actual_value


def _convert_to_bool(actual_value: int | float | str | bool) -> bool:
    """Convert a value to boolean with QVariant-aware logic."""
    if isinstance(actual_value, bool):
        return actual_value
    elif isinstance(actual_value, str):
        return actual_value.lower() in ("true", "1", "yes", "on")
    else:
        return bool(actual_value)


def _coerce_strict_bool(field_name: str, raw_value: Any) -> bool:
    """Convert TOML data to a strict boolean value or raise an informative error."""
    candidate = getattr(raw_value, "value", raw_value)

    if isinstance(candidate, bool):
        return candidate

    if isinstance(candidate, Number) and not isinstance(candidate, bool):
        if candidate in (0, 1):
            return bool(candidate)
        raise ValueError(
            f"Field '{field_name}' expected a boolean-compatible number, got {candidate!r}."
        )

    if isinstance(candidate, str):
        normalized = candidate.strip().lower()
        if normalized in _BOOL_TRUE_VALUES:
            return True
        if normalized in _BOOL_FALSE_VALUES:
            return False

    raise ValueError(
        "Field '{field}' expected a boolean value, received {type_name}: {value!r}".format(
            field=field_name,
            type_name=type(candidate).__name__,
            value=candidate,
        )
    )


ParameterValue = int | float | str | date | bool
