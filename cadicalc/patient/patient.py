"""Module for the Patient class and associated Data."""

import inspect
import logging
import typing
from dataclasses import dataclass
from datetime import date
from enum import Enum
from typing import Any, Literal, Optional, Type, Union

import tomlkit
import tomlkit.items
import tomlkit.toml_document

import cadicalc.patient.medical_data as medical_data
import cadicalc.patient.util as util

ParameterValue = int | float | str | date | bool


@dataclass
class Parameters:
    """Class for handling parameters from a CSV file.

    The Attributes are the parameters that are used to calculate the risk of a patient.
    These get validated post initialization.
    """

    dob: medical_data.Dob
    sex: medical_data.Sex
    # The region the patient lives in
    region: util.Region
    # Height in cm
    height: medical_data.Height
    # Weightutil. in kg
    weight: medical_data.Weight
    # Body mass index in kg/m^2
    # calculated from weight and height
    # the lowest range is 10, the highest is 200
    # a value below 10 is considered incompatible with life
    # the highest value recorded is 186, we add a bit of a buffer
    # if someone wants to go for a new record
    bmi: int

    ethnicity: util.MaybeUnknown[medical_data.Ethnicity]
    smoking_status: medical_data.SmokingStatus
    arterial_hypertension: util.MaybeUnknown[bool]
    blood_pressure: medical_data.BloodPressure
    diabetis_mellitus: util.MaybeUnknown[bool]
    alcohol_consumption: util.MaybeUnknown[bool]
    # Months since the first cardio-vascular event
    time_since_first_event: int  # months since
    coronary_heart_disease: util.MaybeUnknown[bool]
    myokardial_infarction: util.MaybeUnknown[bool]
    heart_insufficiency: util.MaybeUnknown[medical_data.HeartInsufficiency]
    lvef: int  # in percent
    atrial_fibrillation: util.MaybeUnknown[bool]
    pavk: util.MaybeUnknown[bool]
    embolic_vascular_occlusion: util.MaybeUnknown[medical_data.EmbolicVascularOcclusion]
    # has a stroke occured
    stroke: util.MaybeUnknown[bool]
    tia: util.MaybeUnknown[bool]
    cerebral_hemorrhage: util.MaybeUnknown[bool]
    aortic_plaques: util.MaybeUnknown[bool]
    abdominal_aortic_aneurysm: util.MaybeUnknown[bool]
    pulmonary_embolism: util.MaybeUnknown[bool]
    previous_bleeding: util.MaybeUnknown[bool]  # or tendency to bleed
    chronic_kidney_insufficiency: util.MaybeUnknown[bool]
    chronic_lung_disease: util.MaybeUnknown[bool]
    chronic_liver_disease: util.MaybeUnknown[bool]
    cardiac_device_implantation: util.MaybeUnknown[bool]
    antiplatelet_therapy: medical_data.AntiplateletTherapy
    ace_inhibitor: util.Drug
    angiotensin_receptor_blocker: util.Drug
    mineralocorticoid_receptor_antagonist: util.Drug
    sacubitril_valsartan: util.Drug
    sglt_inhibitor: util.Drug
    beta_blocker: util.Drug
    diuretics: medical_data.Diuretics
    calcium_channel_blocker: util.Drug
    statins: Optional[medical_data.Statins]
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
    cholesterol: medical_data.Cholesterol
    hemoglobin: int  # g/dL

    # def __post_init__(self) -> None:
    #     """Post initialization validation."""
    #     for _field, value in self.__dict__.items():
    #         self.apply_validators(_field, value)

    #         # convert all MaybeUnknown values to MaybeUnknown objects
    #         util.convert_to_maybe_unknown(self, _field, value)

    #     # TODO impl convert from basic types to medical_data types
    #     if isinstance(self.dob, str):
    #         self.dob = medical_data.Dob(date_of_birth=date.fromisoformat(self.dob))

    def apply_validators(self, _field, value) -> None:  # type: ignore  # noqa: ANN001, D102
        if (  # we need to do this the hacky way
            # pylint: disable=no-member
            validator := self.__dataclass_fields__[_field].metadata.get("validator")
        ) is not None:
            validator.validate(value)
            self.__dict__[_field] = value

    def __str__(self) -> str:
        return "\n".join(
            # pylint: disable=no-member
            [f"{key} = {value}" for key, value in self.__dataclass_fields__.items()]
        )

    def as_string(self) -> str:
        """Return the parameters as a string for Toml Serialization."""
        return str(self)

    @staticmethod
    def _is_maybeUnknown(field_type: Type) -> bool:
        unpacked_type = Parameters._extract_union_types(field_type)
        if isinstance(unpacked_type, tuple):
            return any(typing.get_origin(t) is util.MaybeUnknown for t in unpacked_type)
        return typing.get_origin(field_type) is util.MaybeUnknown

    @staticmethod
    def _parse_maybe_unknown(value, field_type, field_name) -> util.MaybeUnknown:
        # Check if the value is None or "Unknown"
        if value is None or value == "Unknown":
            return util.MaybeUnknown(None)
        # Check if the value is an instance of the expected field type
        elif isinstance(value, field_type.__args__):  # type:
            return util.MaybeUnknown(value)
        else:
            # Attempt to parse the value using the from_toml method if available
            if hasattr(cl := field_type.__args__[0], "from_toml") and callable(
                cl.from_toml
            ):
                return util.MaybeUnknown(
                    field_type.__args__[0].from_toml(value)  # type: ignore
                )
            else:
                # try to assign directly
                return util.MaybeUnknown(value)

    @staticmethod
    def _extract_union_types(t: Type) -> tuple[Type, ...]:
        origin: Type
        if (origin := typing.get_origin(t)) is not None:  # type: ignore
            if origin == Union:
                return t.__args__
        return (t,)

    @staticmethod
    def _handle_exact_match(field_type: Type, value) -> bool:
        return value.__class__ is field_type or (
            hasattr(field_type, "__supertype__")
            and isinstance(value, field_type.__supertype__)
        )

    @staticmethod
    def _handle_optional(field_type: Type) -> bool:
        return typing.get_origin(field_type) is Union and field_type.__args__[
            1
        ] is type(None)

    @staticmethod
    def _handle_constructible(field_type: Type, value) -> bool:
        return any(
            isinstance(value, Parameters._extract_union_types(t.__class__))
            for t in typing.get_args(field_type) or (field_type,)
        )

    @staticmethod
    def _parse_field_toml(
        field_name: str,
        field_type: Type,
        value,
        parameters: dict,
    ) -> None:
        if Parameters._handle_exact_match(field_type, value):
            parameters[field_name] = value
        elif Parameters._is_maybeUnknown(field_type):
            parameters[field_name] = Parameters._parse_maybe_unknown(
                value, field_type, field_name
            )
        elif Parameters._handle_optional(field_type):
            parameters[field_name] = value
        elif Parameters._handle_constructible(field_type, value):
            parameters[field_name] = field_type(value)
        elif hasattr(field_type, "from_toml") and callable(field_type.from_toml):
            parameters[field_name] = field_type.from_toml(value)
        elif hasattr(field_type, "__init__") and isinstance(
            value,
            list(inspect.signature(field_type.__init__).parameters.values())[
                1
            ].annotation,
        ):
            parameters[field_name] = field_type(value)
        elif inspect.isclass(field_type) and issubclass(field_type, Enum):
            if value in field_type.__members__:  # type: ignore
                parameters[field_name] = field_type(value)
        else:
            logging.error(
                "Field `%s` not supported, expected field to be type %s, but got %s",
                field_name,
                field_type.__name__,
                type(value).__name__,
            )

    @staticmethod
    def from_toml(toml_data: dict[str, Any]) -> "Parameters | ValueError":
        """Create a Parameters instance from a TOML dictionary."""
        parameters: dict[str, Any] = {}

        for field in Parameters.__dataclass_fields__.values():
            field_name = field.name
            field_type = field.type
            value = toml_data.get(field_name)
            Parameters._parse_field_toml(field_name, field_type, value, parameters)

        plist = Parameters.__dataclass_fields__.keys()

        # check all missing fields
        # if they are optional, they will be set to None
        for field in plist:
            if field not in parameters and Parameters._is_maybeUnknown(
                type(Parameters.__dataclass_fields__[field].type)
            ):
                parameters[field] = None

        if any((x not in parameters for x in plist)):
            logging.error(
                msg := "Some fields are not in the dataclass fields: {}".format(
                    ", ".join(set(plist) - set(parameters.keys()))
                ),
            )
            raise ValueError(msg)

        ret = Parameters(**parameters)
        # now run the validators
        # TODO implement validators from global store

        return ret

    def as_toml(self) -> dict[str, util.TomlType]:
        """Return the parameters as a string for Toml Serialization."""
        doc = tomlkit.toml_document.TOMLDocument()
        for key, value in self.__dict__.items():
            if isinstance(value, util.tomlconvertible):
                doc.add(key, tomlkit.item(value))
            elif hasattr(value, "as_toml") and callable(value.as_toml):
                toml_value = value.as_toml()
                assert isinstance(
                    toml_value, util.tomlconvertible
                ), "Value must be a toml item"
                doc.add(key, tomlkit.item(toml_value))
            else:
                logging.warning(
                    "Value `%s` of field `%s` not supported, trying to add as string",
                    value,
                    key,
                )
                doc.add(key, tomlkit.item(str(value)))

        return dict(doc.items())


# TODO allow the table to display more complex data
def _to_value_dict(values: dict) -> dict[str, str]:
    """Convert a dictionary to a dictionary of ParameterValues."""
    parameter_list = {}

    for key, value in values.items():
        _process_value(key, value, parameter_list)
    return parameter_list


def _process_value(
    key: str, value: ParameterValue | dict | list, parameter_values: dict
) -> None:
    """Process a value and add it to the parameter list."""
    match value:  # TODO dont convert to string, but convert to a all types displayable by Qt
        case _ if isinstance(value, ParameterValue):
            parameter_values[key] = str(value)
        case list():
            parameter_values[key] = ", ".join(value)
        case dict():
            _process_dict(key, value, parameter_values)
        case util.MaybeUnknown():
            if value.data is None:
                parameter_values[key] = "Unknown"
            else:
                _process_value(key, value.data, parameter_values)
        case Enum():
            parameter_values[key] = value.value
        case _ if hasattr(value, "as_value_list") and callable(value.as_value_list):  # type: ignore
            parameter_values[key] = ", ".join(value.as_value_list())  # type: ignore
        case _:
            raise ValueError(f"Value {value} not supported.")


def _process_dict(key: str, value: dict, parameter_list: dict) -> None:
    """Process a dictionary and add it to the parameter list."""
    for k, v in value.items():
        _process_value(f"{key}.{k}", v, parameter_list)


@dataclass
class Patient:
    """Data class for storing patient data."""

    parameters: Parameters
    name: str
    BetaSelector = Literal[  # NOSONAR # False positive, this is a static type
        "Univariate", "Multivariate w/o Biomarkers", "Multivariate w Biomarkers"
    ]

    def age(self) -> int:
        """Return the age of the patient.

        Returns:
            The age of the patient by subtracting the date of birth from the current date.
        """
        return (date.today() - self.parameters.dob.date_of_birth).days // 365

    def get_beta_values(self, selector: BetaSelector, select_keys: list[str]) -> dict:
        """Return the beta values of the patient.

        Returns:
            A dictionary of beta values.
        """
        raise NotImplementedError

    def as_toml(self) -> tomlkit.TOMLDocument:
        """Return the patient as a string for toml serialization."""
        doc = tomlkit.toml_document.TOMLDocument()
        doc.add("name", tomlkit.string(self.name))

        for key, value in self.parameters.as_toml().items():
            doc.add(key, tomlkit.item(value))

        return doc

    def as_value_dict(self) -> dict[str, str]:
        """Return the patient as a dict."""
        return _to_value_dict(self.parameters.__dict__)

    @staticmethod
    def from_toml(toml_data: dict) -> "Patient":
        """Return the patient as a string for Toml Serialization."""
        name = toml_data.pop("name")
        param = Parameters.from_toml(toml_data)
        if isinstance(param, ValueError):
            raise param
        return Patient(parameters=param, name=name)
