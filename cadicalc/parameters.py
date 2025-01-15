"""Data class for storing a patient's medical data."""

import inspect
import logging
import typing
from dataclasses import dataclass
from datetime import date
from enum import Enum
from typing import Any, Optional, Type, Union

import tomlkit
import tomlkit.toml_document

from . import country, medical_data, util


@dataclass
class Parameters:
    """Class for handling parameters from a CSV file.

    The Attributes are the parameters that are used to calculate the risk of a patient.
    These get validated post initialization.
    """

    dob: medical_data.Dob
    sex: medical_data.Sex
    # The region the patient lives in
    region: country.Region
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
    def _parse_maybe_unknown(value: Any, field_type: Type, field_name: str) -> util.MaybeUnknown:  # noqa: ANN401
        # Check if the value is None or "Unknown"
        if value is None or value == "Unknown":
            return util.MaybeUnknown(None)
        # Check if the value is an instance of the expected field type
        elif isinstance(value, field_type.__args__):
            return util.MaybeUnknown(value)
        else:
            # Attempt to parse the value using the from_toml method if available
            if hasattr(cl := field_type.__args__[0], "from_toml") and callable(cl.from_toml):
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
    def _handle_exact_match(field_type: Type, value: Any) -> bool:  # noqa: ANN401
        return value.__class__ is field_type or (
            hasattr(field_type, "__supertype__") and isinstance(value, field_type.__supertype__)
        )

    @staticmethod
    def _handle_optional(field_type: Type) -> bool:
        return typing.get_origin(field_type) is Union and field_type.__args__[1] is type(None)

    @staticmethod
    def _handle_constructible(field_type: Type, value: Any) -> bool:  # noqa: ANN401
        return any(
            isinstance(value, Parameters._extract_union_types(t.__class__))
            for t in typing.get_args(field_type) or (field_type,)
        )

    @staticmethod
    def _parse_field_toml(
        field_name: str,
        field_type: Type,
        value: Any,  # noqa: ANN401
        parameters: dict,
    ) -> None:
        if Parameters._handle_exact_match(field_type, value):
            parameters[field_name] = value
        elif Parameters._is_maybeUnknown(field_type):
            parameters[field_name] = Parameters._parse_maybe_unknown(value, field_type, field_name)
        elif Parameters._handle_optional(field_type):
            if value is None:
                parameters[field_name] = None
            else:
                # pass to inner constructor
                # Todo possibly needs parsing for different construction types
                if hasattr(field_type.__args__[0], "from_toml") and callable(
                    field_type.__args__[0].from_toml
                ):
                    parameters[field_name] = field_type.__args__[0].from_toml(value)
                else:
                    parameters[field_name] = value
        elif Parameters._handle_constructible(field_type, value):
            parameters[field_name] = field_type(value)
        elif hasattr(field_type, "from_toml") and callable(field_type.from_toml):
            parameters[field_name] = field_type.from_toml(value)
        elif hasattr(field_type, "__init__") and isinstance(
            value,
            list(inspect.signature(field_type.__init__).parameters.values())[1].annotation,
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
    def from_toml(toml_data: dict[str, Any]) -> "Parameters":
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
                assert isinstance(toml_value, util.tomlconvertible), "Value must be a toml item"
                doc.add(key, tomlkit.item(toml_value))
            else:
                logging.warning(
                    "Value `%s` of field `%s` not supported, trying to add as string",
                    value,
                    key,
                )
                doc.add(key, tomlkit.item(str(value)))

        return dict(doc.items())


ParameterValue = int | float | str | date | bool
