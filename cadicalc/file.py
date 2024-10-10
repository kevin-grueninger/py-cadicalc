"""Module for importing data from files and parsing."""

import logging
from dataclasses import dataclass, field
from datetime import datetime
from enum import Enum
from os import PathLike
from types import NoneType
from typing import Literal, Self, TypeVar

import pycountry_convert
from tomlkit import TOMLDocument
from typing_extensions import Generic

import cadicalc.country as country
from cadicalc.config import Config
from cadicalc.patient import Patient


class TomlWriter:
    """Baseclass for writing data to a toml document object."""

    def __init__(self, title: str):
        self.title = title
        self.toml_data = {}

    def write_toml(self, document: TOMLDocument) -> None:
        """Write the data to a toml document."""
        table = toml.table()
        for key, value in self.toml_data.items():
            table[key] = value

        document.add(toml.nl())
        if self.title:
            document.add(self.title, table)
        else:
            for key, value in self.toml_data.items():
                document.add(key, value)
        document.add(toml.nl())


@dataclass
class HeartInsufficiency(TomlWriter):
    """Heart Insufficiency details."""

    first_diagnosis: str
    last_treatment_in_hospital: str
    nyha_stage: int

    def __post_init__(self) -> None:
        super().__init__("Heart Insufficiency")
        self.toml_data["first_diagnosis"] = self.first_diagnosis
        self.toml_data["last_treatment_in_hospital"] = self.last_treatment_in_hospital
        self.toml_data["nyha_stage"] = self.nyha_stage

    def __str__(self) -> str:
        return (
            f"first_diagnosis = {self.first_diagnosis} \n"
            f"last_treatment_in_hospital = {self.last_treatment_in_hospital} \n"
            f"nyha_stage = {self.nyha_stage}"
        )


@dataclass
class BloodPressure(TomlWriter):
    """Blood pressure of a patient. in mmHg."""

    systolic: float
    diastolic: float

    def __post_init__(self) -> None:
        super().__init__("Blood Pressure")
        self.toml_data["systolic"] = self.systolic
        self.toml_data["diastolic"] = self.diastolic

    def __str__(self) -> str:
        return f"systolic = {self.systolic} mmHg \ndiastolic = {self.diastolic} mmHg"


@dataclass
class EmbolicVascularOcclusion(TomlWriter):
    """Embolic Vascular Occlusion details."""

    peripheral: str
    cerebro_vascular: str

    def __post_init__(self) -> None:
        super().__init__("Embolic Vascular Occlusion")
        self.toml_data["peripheral"] = self.peripheral
        self.toml_data["cerebro_vascular"] = self.cerebro_vascular

    def __str__(self) -> str:
        return f"peripheral = {self.peripheral} \ncerebro_vascular = {self.cerebro_vascular}"


@dataclass
class AntiplateletTherapy(TomlWriter):
    """Antiplatelet Therapy details."""

    aspirin_plus_dual_antiplatelet: str
    aspirin_plus_low_dose_doac: str
    aspirin: str
    marcumar_falithrom: str

    def __post_init__(self) -> None:
        super().__init__("Antiplatelet Therapy")
        self.toml_data["aspirin_plus_dual_antiplatelet"] = self.aspirin_plus_dual_antiplatelet
        self.toml_data["aspirin_plus_low_dose_doac"] = self.aspirin_plus_low_dose_doac
        self.toml_data["aspirin"] = self.aspirin
        self.toml_data["marcumar_falithrom"] = self.marcumar_falithrom

    def __str__(self) -> str:
        return (
            f"aspirin_plus_dual_antiplatelet = {self.aspirin_plus_dual_antiplatelet} \n"
            f"aspirin_plus_low_dose_doac = {self.aspirin_plus_low_dose_doac} \n"
            f"aspirin = {self.aspirin} \n"
            f"marcumar_falithrom = {self.marcumar_falithrom}"
        )


@dataclass
class Diuretics(TomlWriter):
    """Diuretics details."""

    loop_diuretics: str
    torasemide: str
    furosemide: str
    thiazide_diuretics: str

    def __post_init__(self) -> None:
        super().__init__("Diuretics")
        self.toml_data["loop_diuretics"] = self.loop_diuretics
        self.toml_data["torasemide"] = self.torasemide
        self.toml_data["furosemide"] = self.furosemide
        self.toml_data["thiazide_diuretics"] = self.thiazide_diuretics

    def __str__(self) -> str:
        return (
            f"loop_diuretics = {self.loop_diuretics} \n"
            f"torasemide = {self.torasemide} \n"
            f"furosemide = {self.furosemide} \n"
            f"thiazide_diuretics = {self.thiazide_diuretics}"
        )


@dataclass
class Statins(TomlWriter):
    """Statins details."""

    fluvastatin: str
    pravastatin: str
    simvastatin: str
    atorvastatin: str
    lovastatin: str
    rosuvastatin: str

    def __post_init__(self) -> None:
        super().__init__("Statins")
        self.toml_data["fluvastatin"] = self.fluvastatin
        self.toml_data["pravastatin"] = self.pravastatin
        self.toml_data["simvastatin"] = self.simvastatin
        self.toml_data["atorvastatin"] = self.atorvastatin
        self.toml_data["lovastatin"] = self.lovastatin
        self.toml_data["rosuvastatin"] = self.rosuvastatin

    def __str__(self) -> str:
        return (
            f"fluvastatin = {self.fluvastatin} \n"
            f"pravastatin = {self.pravastatin} \n"
            f"simvastatin = {self.simvastatin} \n"
            f"atorvastatin = {self.atorvastatin} \n"
            f"lovastatin = {self.lovastatin} \n"
            f"rosuvastatin = {self.rosuvastatin}"
        )


@dataclass
class Cholesterol(TomlWriter):
    """Cholesterol details."""

    total: float
    hdl: float
    ldl: float

    def __post_init__(self) -> None:
        super().__init__("Cholesterol")
        self.toml_data["total"] = self.total
        self.toml_data["hdl"] = self.hdl
        self.toml_data["ldl"] = self.ldl

    def __str__(self) -> str:
        return (
            f"total = {self.total} mg/dL \n" f"hdl = {self.hdl} mg/dL \n" f"ldl = {self.ldl} mg/dL"
        )


# TODO implement loaders and validators
T = TypeVar("T")


class Validator(Generic[T]):
    """Base class for validating data."""

    @staticmethod
    def validate(data: T) -> bool:
        """Validate the data."""
        ...


class RangeValidator(Generic[T], Validator[T]):
    """Validates data within a range."""

    def __init__(self, min_value: T, max_value: T, only_warning: bool = False):
        self.min_value = min_value
        self.max_value = max_value
        self.only_warning = only_warning

    def validate(self, value: T) -> ValueError | None:
        """Validate the data."""
        if not (self.min_value <= value <= self.max_value):
            logging.warning("Value %s not in range %s - %s", value, self.min_value, self.max_value)
            if not self.only_warning:
                raise ValueError(f"Value {value} not in range {self.min_value} - {self.max_value}")


def range_validated_field(min_value: T, max_value: T, only_warning: bool = False) -> T:
    """Return a field with a range validator."""
    return field(
        default=None,
        metadata={"validator": (RangeValidator[type](min_value, max_value, only_warning))},
    )


def validated_field(type: T, validator: Validator[T]) -> None:
    """Return a field with a custom validator."""
    return field(default=None, metadata={"validator": validator})


class Sex(TomlWriter):
    """Handles the patient's sex."""

    class _Sex(Enum):
        Male = "Male"
        Female = "Female"
        Other = "Other"

    def __init__(self, value: Literal["Male", "Female", "Other"]):
        self.sex = Sex._Sex(value)
        TomlWriter.__init__(self, title=None)
        self.toml_data["sex"] = self.sex.value

    def __str__(self) -> str:
        return self.sex.value

    def as_string(self) -> str:
        """Convert to string representation for toml serialization."""
        return self.sex.value


Sex.Male = Sex("Male")
Sex.Female = Sex("Female")
Sex.Other = Sex("Other")


Height = int  # in cm
Weight = int  # in kg


class Region(TomlWriter):
    """Region of the patient."""

    def __init__(self, region: str):
        self.region = region
        super().__init__("Region")
        self.toml_data["region"] = self.region

    def __str__(self) -> str:
        return f"region = {self.region}"

    @staticmethod
    def get_region(region: country.CountryName) -> Self | None:
        """Return the region from country name."""
        return Region(country.country_to_region(region))

    @staticmethod
    def from_country_code(country_code: country.CountryCode) -> Self | None:
        """Return the region from a country code."""
        name = pycountry_convert.country_alpha2_to_country_name(country_code)
        return Region.get_region(name)


class SmokingStatus(Enum):
    """Smoking status of the patient."""

    Never = "Never"
    Former = "Former"  # > 6 months
    Current = "Current"

    def __str__(self) -> str:
        return self.value

    def as_string(self) -> str:
        """Convert to string representation for toml serialization."""
        return self.value


@dataclass
class MaybeUnknown(Generic[T]):
    """Holds data that might be unknown.

    This is to signal that a None value is not equivalent to a `No` value.
    """

    data: T | None

    def __str__(self) -> str:
        if self.data is None:
            return "Unknown"
        else:
            return str(self.data)

    def as_string(self) -> str:
        """Convert to string representation for toml serialization."""
        return str(self)


@dataclass
class Parameters:
    """Class for handling parameters from a CSV file.

    The Attributes are the parameters that are used to calculate the risk of a patient.
    These get validated post initialization.
    """

    sex: Sex
    # The region the patient lives in
    region: Region
    smoking_status: SmokingStatus
    arterial_hypertonia: MaybeUnknown[bool]
    blood_pressure: BloodPressure
    diabetis_mellitus: MaybeUnknown[bool]
    alcohol_consumption: bool
    time_since_first_event: float
    coronal_heart_disease: bool
    myokardial_infarction: bool
    heart_insufficiency: HeartInsufficiency
    lvef: int
    atrial_fibrillation: bool
    pavk: bool
    embolic_vascular_occlusion: EmbolicVascularOcclusion
    stroke: bool
    tia: datetime
    cerebral_hemorrhage: bool
    aortic_plaques: bool
    abdominal_aortic_aneurysm: bool
    pulmonary_embolism: bool
    stattgehabter_blutungen: bool
    chronische_niereninsuffizienz: bool
    chronische_lungenerkrankung: bool
    chronische_leberinsuffizienz: bool
    kardiale_deviceimplantation: bool
    antiplatelet_therapy: AntiplateletTherapy
    ace_inhibitor: bool
    angiotensin_receptor_blocker: bool
    mineralocorticoid_receptor_antagonist: bool
    sacubitril_valsartan: bool
    sglt_inhibitor: bool
    beta_blocker: bool
    diuretics: Diuretics
    calcium_channel_blocker: bool
    statins: Statins
    ezetimibe: bool
    pcsk9_inhibitor: bool
    sodium: float
    creatinine: float
    egfr: float
    cystatin_c: float
    gdf_15: float
    total_bilirubin: float
    alt: float
    ast: float
    troponin_t_hs_ctnt: float
    nt_probnp: float
    st2: float
    hs_crp: float
    cholesterol: Cholesterol
    hemoglobin: float
    age: RangeValidator[int] = range_validated_field(  # noqa: RUF009
        0, 120
    )  # type:ignore
    height: RangeValidator[Height] = range_validated_field(  # noqa: RUF009
        0, 300
    )  # only for sanity check
    weight: RangeValidator[Weight] = range_validated_field(  # noqa: RUF009
        0, 800
    )  # only for sanity check
    # Body mass index in kg/m^2
    # calculated from weight and height
    # the lowest range is 10, the highest is 200
    # a value below 10 is considered incompatible with life
    # the highest value recorded is 186, we add a bit of a buffer
    # if someone wants to go for a new record
    bmi: RangeValidator[int] = range_validated_field(10, 200)  # noqa: RUF009

    def __post_init__(self) -> None:
        """Post initialization validation."""
        for _field, value in self.__dict__.items():
            if (  # we need to do this the hacky way
                validator := self.__dataclass_fields__[_field].metadata.get("validator")  # pylint: disable=no-member
            ) is not None:
                validator.validate(value)
                self.__dict__[_field] = value

            # convert all MaybeUnknown values to MaybeUnknown objects
            if self.__dataclass_fields__[_field].type.__name__ == MaybeUnknown.__name__:  # pylint: disable=no-member
                maybe_unknown_type = self.__dataclass_fields__[_field].type.__args__[0]  # pylint: disable=no-member
                if value is None and maybe_unknown_type is not NoneType:
                    self.__dict__[_field] = MaybeUnknown[maybe_unknown_type](None)
                else:
                    self.__dict__[_field] = MaybeUnknown[maybe_unknown_type](
                        maybe_unknown_type(value)
                    )

    def __str__(self) -> str:
        return "\n".join([f"{key} = {value}" for key, value in self.__dataclass_fields__.items()])  # pylint: disable=no-member

    def as_string(self) -> str:
        """Return the parameters as a string for Toml Serialization."""
        return str(self)


# TODO implement Table data format
class XslxData:
    """Class for handling data from an XSLX file."""

    @staticmethod
    def import_xslx(filename: PathLike[str]) -> Self | None:
        """Import data from an XSLX file."""


def import_patient_data(filename: PathLike[str]) -> Patient | None:
    """Import patient data from a file.

    Delegates to the appropriate import function based on the file extension
    or type.
    """


def save_patient_data(patient: Patient, config: Config) -> OSError | None:
    """Save the patiend data to a toml file."""
    try:
        with open(config.data_file, "r+", encoding="utf-8") as file:
            file.seek(0)
            file.write(str(patient))
    except OSError as error:
        logging.error("Error saving patient data: %s", error)
        return error


## testing

if __name__ == "__main__":
    import tomlkit as toml

    default_parameters = Parameters(
        age=45,
        sex=Sex.Male,
        height=180.0,
        weight=80.0,
        bmi=200,
        region="DE",
        smoking_status=SmokingStatus.Former,
        arterial_hypertonia=None,
        blood_pressure=BloodPressure(0, 0),
        diabetis_mellitus=None,
        alcohol_consumption=False,
        time_since_first_event=0.0,
        coronal_heart_disease=False,
        myokardial_infarction=False,
        heart_insufficiency=HeartInsufficiency("", "", 0),
        lvef=0,
        atrial_fibrillation=False,
        pavk=False,
        embolic_vascular_occlusion=EmbolicVascularOcclusion("", ""),
        stroke=False,
        tia=datetime.now(),
        cerebral_hemorrhage=False,
        aortic_plaques=False,
        abdominal_aortic_aneurysm=False,
        pulmonary_embolism=False,
        stattgehabter_blutungen=False,
        chronische_niereninsuffizienz=False,
        chronische_lungenerkrankung=False,
        chronische_leberinsuffizienz=False,
        kardiale_deviceimplantation=False,
        antiplatelet_therapy=AntiplateletTherapy("", "", "", ""),
        ace_inhibitor=False,
        angiotensin_receptor_blocker=False,
        mineralocorticoid_receptor_antagonist=False,
        sacubitril_valsartan=False,
        sglt_inhibitor=False,
        beta_blocker=False,
        diuretics=Diuretics("", "", "", ""),
        calcium_channel_blocker=False,
        statins=Statins("", "", "", "", "", ""),
        ezetimibe=False,
        pcsk9_inhibitor=False,
        sodium=0.0,
        creatinine=0.0,
        egfr=0.0,
        cystatin_c=0.0,
        gdf_15=0.0,
        total_bilirubin=0.0,
        alt=0.0,
        ast=0.0,
        troponin_t_hs_ctnt=0.0,
        nt_probnp=0.0,
        st2=0.0,
        hs_crp=0.0,
        cholesterol=Cholesterol(0.0, 0.0, 0.0),
        hemoglobin=0.0,
    )

    d = toml.document()
    for key, value in default_parameters.__dict__.items():
        if isinstance(value, TomlWriter):
            value.write_toml(d)
        else:
            try:
                d[key] = value
            except toml.exceptions.ConvertError:
                if hasattr(value, "as_string"):
                    d[key] = value.as_string()
                else:
                    d[key] = str(value)

    # save a default parameters object to a toml file
    with open("parameters.toml", "w", encoding="utf-8") as file:
        file.write(d.as_string())
