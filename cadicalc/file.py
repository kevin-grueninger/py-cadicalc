"""Module for importing data from files and parsing."""

import logging
from dataclasses import dataclass, field
from datetime import datetime
from os import PathLike
from typing import Self, TypeVar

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
        document.add(self.title, table)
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

    def __init__(self, min_value: T, max_value: T):
        self.min_value = min_value
        self.max_value = max_value

    def validate(self, value: T) -> ValueError | None:
        """Validate the data."""
        if not (self.min_value <= value <= self.max_value):
            raise ValueError(f"Value {value} not in range {self.min_value} - {self.max_value}")


def range_validated_field(min_value: T, max_value: T) -> T:
    """Return a field with a range validator."""
    return field(
        default=None,
        metadata={"validator": (RangeValidator[type](min_value, max_value))},
    )


def validated_field(type: T, validator: Validator[T]) -> None:
    """Return a field with a custom validator."""
    return field(default=None, metadata={"validator": validator})


class Sex(TomlWriter):
    """Tagged union for the patient's sex."""

    class Male:
        """Denotes Male sex."""

        pass

    class Female:
        """Denotes Female sex."""

        pass

    @dataclass
    class Other:
        """Denotes all other."""

        name: str

    Male = Male
    Female = Female
    Other = Other

    def __init__(self):
        super().__init__(title="Sex")
        self.toml_data["sex"] = self.__class__.__name__

    def __str__(self) -> str:
        return self.__class__.__name__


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


@dataclass
class Parameters:
    """Class for handling parameters from a CSV file.

    The Attributes are the parameters that are used to calculate the risk of a patient.
    These get validated post initialization.
    """

    sex: Sex
    bmi: float
    region: Region
    smoking_status: str
    arterial_hypertonia: str
    blood_pressure: BloodPressure
    diabetis_mellitus: bool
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

    def __post_init__(self) -> None:
        """Post initialization validation."""
        for _field, value in self.__dict__.items():
            if (  # we need to do this the hacky way
                validator := self.__dataclass_fields__[_field].metadata.get("validator")  # pylint: disable=no-member
            ) is not None:
                validator.validate(value)
                self.__dict__[_field] = value

    def __str__(self) -> str:
        return (
            f"age={self.age}\nsex={self.sex}\nheight={self.height}\nweight={self.weight}\n"
            f"bmi={self.bmi}\nregion={self.region}\nsmoking_status={self.smoking_status}\n"
            f"arterial_hypertonia={self.arterial_hypertonia}\nblood_pressure={self.blood_pressure}\n"
            f"diabetis_mellitus={self.diabetis_mellitus}\nalcohol_consumption={self.alcohol_consumption}\n"
            f"time_since_first_event={self.time_since_first_event}\ncoronal_heart_disease={self.coronal_heart_disease}\n"
            f"myokardial_infarction={self.myokardial_infarction}\nheart_insufficiency={self.heart_insufficiency}\n"
            f"lvef={self.lvef}\natrial_fibrillation={self.atrial_fibrillation}\npavk={self.pavk}\n"
            f"embolic_vascular_occlusion={self.embolic_vascular_occlusion}\nstroke={self.stroke}\n"
            f"tia={self.tia}\ncerebral_hemorrhage={self.cerebral_hemorrhage}\naortic_plaques={self.aortic_plaques}\n"
            f"abdominal_aortic_aneurysm={self.abdominal_aortic_aneurysm}\npulmonary_embolism={self.pulmonary_embolism}\n"
            f"stattgehabter_blutungen={self.stattgehabter_blutungen}\nchronische_niereninsuffizienz={self.chronische_niereninsuffizienz}\n"
            f"chronische_lungenerkrankung={self.chronische_lungenerkrankung}\nchronische_leberinsuffizienz={self.chronische_leberinsuffizienz}\n"
            f"kardiale_deviceimplantation={self.kardiale_deviceimplantation}\nantiplatelet_therapy={self.antiplatelet_therapy}\n"
            f"ace_inhibitor={self.ace_inhibitor}\nangiotensin_receptor_blocker={self.angiotensin_receptor_blocker}\n"
            f"mineralocorticoid_receptor_antagonist={self.mineralocorticoid_receptor_antagonist}\nsacubitril_valsartan={self.sacubitril_valsartan}\n"
            f"sglt_inhibitor={self.sglt_inhibitor}\nbeta_blocker={self.beta_blocker}\ndiuretics={self.diuretics}\n"
            f"calcium_channel_blocker={self.calcium_channel_blocker}\nstatins={self.statins}\nezetimibe={self.ezetimibe}\n"
            f"pcsk9_inhibitor={self.pcsk9_inhibitor}\nsodium={self.sodium}\ncreatinine={self.creatinine}\negfr={self.egfr}\n"
            f"cystatin_c={self.cystatin_c}\ngdf_15={self.gdf_15}\ntotal_bilirubin={self.total_bilirubin}\nalt={self.alt}\n"
            f"ast={self.ast}\ntroponin_t_hs_ctnt={self.troponin_t_hs_ctnt}\nnt_probnp={self.nt_probnp}\nst2={self.st2}\n"
            f"hs_crp={self.hs_crp}\ncholesterol={self.cholesterol}\nhemoglobin={self.hemoglobin}"
        )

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
        age=0,
        sex=Sex.Male,
        height=0.0,
        weight=0.0,
        bmi=0,
        region="DE",
        smoking_status="",
        arterial_hypertonia="",
        blood_pressure=BloodPressure(0, 0),
        diabetis_mellitus=False,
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
            d[key] = value

    # save a default parameters object to a toml file
    with open("parameters.toml", "w", encoding="utf-8") as file:
        file.write(d.as_string())
