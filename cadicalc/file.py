"""Module for importing data from files and parsing."""

import logging
from dataclasses import dataclass, field
from datetime import date
from enum import Enum
from os import PathLike
from typing import Any, Self, TypeVar

import pycountry_convert
import tomlkit.items
from tomlkit.items import Array, Item, Table
from typing_extensions import Generic

import cadicalc.country as country
import cadicalc.resource as resource
from cadicalc.config import Config
from cadicalc.patient import Patient


def to_toml_item(value) -> Table | Item | Array | str:  # noqa: ANN001
    """Convert a value to a toml item."""
    if isinstance(value, (int, float, str)):
        return toml.item(value)
    if isinstance(value, bool):
        return toml.boolean(value)
    if isinstance(value, list):
        return toml.array(value)
    if hasattr(value, "as_toml"):
        return value.as_toml()
    if isinstance(value, Enum):
        return toml.string(value.value)


class DosageUnitName(Enum):
    """Dosage unit of the drug."""

    mg = "mg"
    g = "g"
    ml = "ml"

    def as_toml(self) -> str:
        """Return the dosage unit as a string for toml serialization."""
        return self.value


class TimeInterval(Enum):
    """Time interval of the drug."""

    day = "day"
    week = "week"
    month = "month"

    def as_toml(self) -> str:
        """Return the time interval as a string for toml serialization."""
        return self.value


class Concentration:
    """Concentration of the drug."""

    unit: DosageUnitName
    amount: TimeInterval

    def as_toml(self) -> str:
        """Return the concentration as a string for toml serialization."""
        return f"{self.amount} / {self.unit}"


@dataclass
class Dosage:
    """Dosage of the drug."""

    concentration: Concentration
    amount: int

    def as_toml(self) -> str:
        """Return the dosage as a string for toml serialization."""
        return f"{self.amount} {self.concentration.as_toml()}"


@dataclass
class Drug:
    """Drug details."""

    name: str
    dosage: Dosage
    producer: str | None

    def __post_init__(self) -> None:
        if self.name is None:
            self.name = "Unknown"
        if self.producer is None:
            self.producer = "Unknown"
        if self.dosage is None:
            self.dosage = Dosage(DosageUnitName.mg, "Unknown")

    def as_toml(self) -> tomlkit.items.InlineTable:
        """Return the drug as a string for toml serialization."""
        table = tomlkit.inline_table()
        table.update(
            {
                "name": self.name,
                "dosage": self.dosage.as_toml(),
                "producer": self.producer,
            }
        )
        return table

    def __str__(self) -> str:
        return f"{self.name} {self.dosage.as_toml()} {self} {self.producer}"


@dataclass
class BloodPressure:
    """Blood pressure of a patient. in mmHg."""

    systolic: int
    diastolic: int

    def as_toml(self) -> tomlkit.items.Table:
        """Return the blood pressure as a string for toml serialization."""
        table = tomlkit.table()
        table.add("systolic", self.systolic)
        table.add("diastolic", self.diastolic)
        return table


@dataclass
class AntiplateletTherapy:
    """Antiplatelet Therapy details."""

    aspirin_plus_dual_antiplatelet: str
    aspirin_plus_low_dose_doac: str
    aspirin: str
    marcumar_falithrom: str

    def as_toml(self) -> tomlkit.items.Table:
        """Return the antiplatelet therapy as a string for toml serialization."""
        table = tomlkit.table()
        table.add("aspirin_plus_dual_antiplatelet", self.aspirin_plus_dual_antiplatelet)
        table.add("aspirin_plus_low_dose_doac", self.aspirin_plus_low_dose_doac)
        table.add("aspirin", self.aspirin)
        table.add("marcumar_falithrom", self.marcumar_falithrom)
        return table


@dataclass
class Diuretics:
    """Diuretics details."""

    loop_diuretics: bool
    torasemide: Drug
    furosemide: Drug
    thiazide_diuretics: Drug

    def __post_init__(self) -> None:
        if self.torasemide == "" or self.torasemide is None:
            self.torasemide = Drug(None, None, None)
        if self.furosemide == "" or self.furosemide is None:
            self.furosemide = Drug(None, None, None)
        if self.thiazide_diuretics == "" or self.thiazide_diuretics is None:
            self.thiazide_diuretics = Drug(None, None, None)

    def as_toml(self) -> tomlkit.items.Table:
        """Return the diuretics as a string for toml serialization."""
        table = tomlkit.table()
        table.add("loop_diuretics", value=self.loop_diuretics)
        table.add("torasemide", self.torasemide.as_toml())
        table.add("furosemide", self.furosemide.as_toml())
        table.add("thiazide_diuretics", self.thiazide_diuretics.as_toml())
        return table


@dataclass
class Statins:
    """Statins details."""

    fluvastatin: bool
    pravastatin: bool
    simvastatin: bool
    atorvastatin: bool
    lovastatin: bool
    rosuvastatin: bool

    def as_toml(self) -> tomlkit.items.Table:
        """Return the statins as a string for toml serialization."""
        table = tomlkit.table()
        table.add("fluvastatin", self.fluvastatin)
        table.add("pravastatin", self.pravastatin)
        table.add("simvastatin", self.simvastatin)
        table.add("atorvastatin", self.atorvastatin)
        table.add("lovastatin", self.lovastatin)
        table.add("rosuvastatin", self.rosuvastatin)
        return table


@dataclass
class Cholesterol:
    """Cholesterol details."""

    total: int  # in mg/mL
    hdl: int  # in mg/mL
    ldl: int  # in mg/mL

    def as_toml(self) -> tomlkit.items.Table:
        """Return the cholesterol as a string for toml serialization."""
        table = tomlkit.table()
        table.add("total", self.total)
        table.add("hdl", self.hdl)
        table.add("ldl", self.ldl)
        return table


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


class _Sex(Enum):
    """Handles the patient's sex."""

    Male = "Male"
    Female = "Female"
    Other = "Other"

    def as_toml(self) -> str:
        """Return the sex as a string for toml serialization."""
        return self.value


Sex = Enum(
    "Sex",
    {"Male": _Sex.Male, "Female": _Sex.Female, "Other": _Sex.Other},
)
Sex.as_toml = _Sex.as_toml


Height = int  # in cm
Weight = int  # in kg


@dataclass
class Region:
    """Region of the patient."""

    region: str

    @staticmethod
    def get_region(region: country.CountryName) -> Self | None:
        """Return the region from country name."""
        return Region(country.country_to_region(region))

    @staticmethod
    def from_country_code(country_code: country.CountryCode) -> Self | None:
        """Return the region from a country code."""
        name = pycountry_convert.country_alpha2_to_country_name(country_code)
        return Region.get_region(name)

    def as_toml(self) -> str:
        """Return the region as a string for toml serialization."""
        return self.region


class SmokingStatus(Enum):
    """Smoking status of the patient."""

    Never = "Never"
    Former = "Former"  # > 6 months
    Current = "Current"

    def as_toml(self) -> str:
        """Return the smoking status as a string for toml serialization."""
        return self.value


@dataclass
class MaybeUnknown(Generic[T]):
    """Holds data that might be unknown.

    This is to signal that a None value is not equivalent to a `No` value.
    """

    data: T | None

    def as_toml(self) -> Any:  # noqa: ANN401
        """Return the data as a string for toml serialization."""
        if self.data is None:
            return "Unknown"

        return self.data.as_toml() if hasattr(self.data, "as_toml") else toml.item(self.data)


@dataclass
class Dob:
    """Date of Birth of the patient."""

    dob: date

    def __post_init__(self) -> None:
        check_all_maybe_unknown(self)

    def as_toml(self) -> str:
        """Return the date of birth as a string for toml serialization."""
        return self.dob.isoformat()


class _Ethnicity(Enum):
    """Ethnicity of the patient.

    Will be filled dynamically from resources/data/ethnicities.txt.
    """

    def as_toml(self) -> str:
        """Append to a toml document."""
        return self.value


class Ethnicity: ...  # noqa: D101


with open("resources/data/ethnicities.txt", "r", encoding="utf-8") as f:
    rm = resource.ResourceManager.instance()
    ethnicities = f.read().splitlines()
    rm.add_resource("data/ethniciites", ethnicities)

    # also add region and subregion names to the Ethnicity enum
    ethnicities.extend(rm.get_resource("region_names"))
    ethnicities.extend([y for x in rm.get_resource("subregion_names").values() for y in x])

    Ethnicity = Enum("Ethnicity", {e: e for e in ethnicities})
    Ethnicity.as_toml = _Ethnicity.as_toml


@dataclass
class HeartInsufficiency:
    """Heart Insufficiency details."""

    class NyhaStage(Enum):
        """NYHA Stage of Heart Insufficiency."""

        StageI = 1
        StageII = 2
        StageIII = 3
        StageIV = 4

    first_diagnosis: date
    # in the last 12 months
    treatment_in_hospital: MaybeUnknown[bool]
    nyha_stage: NyhaStage

    def __post_init__(self) -> None:
        check_all_maybe_unknown(self)

    def as_toml(self) -> tomlkit.items.Table:
        """Return the heart insufficiency as a string for toml serialization."""
        table = tomlkit.table()
        table.add("first_diagnosis", self.first_diagnosis.isoformat())
        table.add("treatment_in_hospital", self.treatment_in_hospital.as_toml())
        table.add("nyha_stage", self.nyha_stage.value)
        return table


@dataclass
class EmbolicVascularOcclusion:
    """Embolic Vascular Occlusion details."""

    peripheral: MaybeUnknown[bool]
    cerebro_vascular: MaybeUnknown[bool]

    def __post_init__(self) -> None:
        check_all_maybe_unknown(self)

    def as_toml(self) -> tomlkit.items.Table:
        """Return the embolic vascular occlusion as a string for toml serialization."""
        table = tomlkit.table()
        table.add("peripheral", self.peripheral.as_toml())
        table.add("cerebro_vascular", self.cerebro_vascular.as_toml())
        return table


def dataclass_field_name(obj, _field: str) -> str:  # noqa: ANN001
    """Return the name of the field in the dataclass."""
    return obj.__dataclass_fields__[_field].type.__name__


def dataclass_field_type_generic(obj, _field: str):  # noqa: ANN001, ANN201
    """Return the type of the field in the dataclass generics."""
    return obj.__dataclass_fields__[_field].type.__args__[0]


def convert_to_maybe_unknown(obj, _field: str, value) -> None:  # noqa: ANN001
    """Convert a field to a MaybeUnknown object if it was defined as such."""
    if dataclass_field_name(obj, _field) == MaybeUnknown.__name__:  # pylint: disable=no-member
        maybe_unknown_type = dataclass_field_type_generic(obj, _field)
        if value is None:
            obj.__dict__[_field] = MaybeUnknown[maybe_unknown_type](None)
        else:
            if isinstance(value, dict):
                value = {k: (MaybeUnknown[maybe_unknown_type](v)) for k, v in value.items()}
            elif isinstance(value, list):
                value = [(MaybeUnknown[maybe_unknown_type](v)) for v in value]
            else:
                value = MaybeUnknown[maybe_unknown_type](value)
            obj.__dict__[_field] = value


def check_all_maybe_unknown(obj) -> None:  # noqa: ANN001
    """Check and set all fields to MaybeUnknown if they were defined as such."""
    for _field, value in obj.__dict__.items():
        convert_to_maybe_unknown(obj, _field, value)


@dataclass
class Parameters:
    """Class for handling parameters from a CSV file.

    The Attributes are the parameters that are used to calculate the risk of a patient.
    These get validated post initialization.
    """

    dob: Dob
    sex: Sex
    # The region the patient lives in
    region: Region
    ethnicity: MaybeUnknown[Ethnicity]
    smoking_status: SmokingStatus
    arterial_hypertonia: MaybeUnknown[bool]
    blood_pressure: BloodPressure
    diabetis_mellitus: MaybeUnknown[bool]
    alcohol_consumption: MaybeUnknown[bool]
    # Months since the first cardio-vascular event
    time_since_first_event: int  # months since
    coronal_heart_disease: MaybeUnknown[bool]
    myokardial_infarction: MaybeUnknown[bool]
    heart_insufficiency: MaybeUnknown[HeartInsufficiency]
    lvef: int  # in percent
    atrial_fibrillation: MaybeUnknown[bool]
    pavk: MaybeUnknown[bool]
    embolic_vascular_occlusion: MaybeUnknown[EmbolicVascularOcclusion]
    # has a stroke occured
    stroke: MaybeUnknown[bool]
    tia: MaybeUnknown[bool]
    cerebral_hemorrhage: MaybeUnknown[bool]
    aortic_plaques: MaybeUnknown[bool]
    abdominal_aortic_aneurysm: MaybeUnknown[bool]
    pulmonary_embolism: MaybeUnknown[bool]
    previous_bleeding: MaybeUnknown[bool]  # or tendency to bleed
    chronic_kidney_insufficiency: MaybeUnknown[bool]
    chronic_lung_disease: MaybeUnknown[bool]
    chronic_liver_disease: MaybeUnknown[bool]
    cardiac_device_implantation: MaybeUnknown[bool]
    antiplatelet_therapy: AntiplateletTherapy
    ace_inhibitor: Drug
    angiotensin_receptor_blocker: Drug
    mineralocorticoid_receptor_antagonist: Drug
    sacubitril_valsartan: Drug
    sglt_inhibitor: Drug
    beta_blocker: Drug
    diuretics: Diuretics
    calcium_channel_blocker: Drug
    statins: Statins | None
    ezetimibe: int  # in mg/d
    pcsk9_inhibitor: Drug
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
    # Height in cm
    height: RangeValidator[Height] = range_validated_field(  # noqa: RUF009
        0, 300
    )  # only for sanity check
    # Weight in kg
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
            self.apply_validators(_field, value)

            # convert all MaybeUnknown values to MaybeUnknown objects
            convert_to_maybe_unknown(self, _field, value)

    def apply_validators(self, _field, value) -> None:  # type: ignore  # noqa: ANN001, D102
        if (  # we need to do this the hacky way
            validator := self.__dataclass_fields__[_field].metadata.get("validator")  # pylint: disable=no-member
        ) is not None:
            validator.validate(value)
            self.__dict__[_field] = value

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
        dob=Dob(date(1994, 8, 18)),
        sex=Sex.Male,
        ethnicity=Ethnicity.Europe,
        height=180.0,
        weight=80.0,
        bmi=200,
        region=Region.get_region("Germany"),
        smoking_status=SmokingStatus.Former,
        arterial_hypertonia=None,
        blood_pressure=BloodPressure(0, 0),
        diabetis_mellitus=None,
        alcohol_consumption=False,
        time_since_first_event=0.0,
        coronal_heart_disease=False,
        myokardial_infarction=False,
        heart_insufficiency=HeartInsufficiency(
            first_diagnosis=date.today(),
            treatment_in_hospital=MaybeUnknown(True),
            nyha_stage=HeartInsufficiency.NyhaStage.StageI,
        ),
        lvef=0,
        atrial_fibrillation=False,
        pavk=False,
        embolic_vascular_occlusion=EmbolicVascularOcclusion("", ""),
        stroke=False,
        tia=date.today(),
        cerebral_hemorrhage=False,
        aortic_plaques=False,
        abdominal_aortic_aneurysm=False,
        pulmonary_embolism=False,
        previous_bleeding=False,
        chronic_kidney_insufficiency=False,
        chronic_lung_disease=False,
        chronic_liver_disease=False,
        cardiac_device_implantation=False,
        antiplatelet_therapy=AntiplateletTherapy("", "", "", ""),
        ace_inhibitor=False,
        angiotensin_receptor_blocker=False,
        mineralocorticoid_receptor_antagonist=False,
        sacubitril_valsartan=False,
        sglt_inhibitor=False,
        beta_blocker=False,
        diuretics=Diuretics(False, "", "", ""),
        calcium_channel_blocker=False,
        statins=Statins([], [], [], [], [], []),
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
        cholesterol=Cholesterol(0, 0, 0),
        hemoglobin=0.0,
    )

    d = toml.document()
    for key, value in default_parameters.__dict__.items():
        val = to_toml_item(value)
        d[key] = val

    # save a default parameters object to a toml file
    with open("parameters.toml", "w", encoding="utf-8") as file:
        file.write(d.as_string())
