"""Module for importing data from files and parsing."""

from collections import namedtuple
from dataclasses import dataclass
from datetime import datetime
from os import PathLike
from typing import Self

from cadicalc.patient import Patient

HeartInsufficiency = namedtuple(
    "HeartInsufficiency",
    ["first_diagnosis", "last_treatment_in_hospital", "nyha_stage"],
)

BloodPressure = namedtuple("BloodPressure", ["systolic", "diastolic"])
EmbolicVascularOcclusion = namedtuple(
    "EmbolicVascularOcclusion", ["peripheral", "cerebro_vascular"]
)
AntiplateletTherapy = namedtuple(
    "AntiplateletTherapy",
    [
        "aspirin_plus_dual_antiplatelet",
        "aspirin_plus_low_dose_doac",
        "aspirin",
        "marcumar_falithrom",
    ],
)
Diuretics = namedtuple(
    "Diuretics",
    ["loop_diuretics", "torasemide", "furosemide", "thiazide_diuretics"],
)
Statins = namedtuple(
    "Statins",
    [
        "fluvastatin",
        "pravastatin",
        "simvastatin",
        "atorvastatin",
        "lovastatin",
        "rosuvastatin",
    ],
)
Cholesterol = namedtuple("Cholesterol", ["total", "hdl", "ldl"])


@dataclass
class Parameters:
    """Class for handling parameters from a CSV file."""

    age: int
    sex: str
    height: float
    weight: float
    bmi: int
    ethnicity: str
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

    def __str__(self) -> str:
        return (
            f"age={self.age}\nsex={self.sex}\nheight={self.height}\nweight={self.weight}\n"
            f"bmi={self.bmi}\nethnicity={self.ethnicity}\nsmoking_status={self.smoking_status}\n"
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


## testing

if __name__ == "__main__":
    import tomlkit as toml

    default_parameters = Parameters(
        age=0,
        sex="",
        height=0.0,
        weight=0.0,
        bmi=0,
        ethnicity="",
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
        d[key] = value

    # save a default parameters object to a toml file
    with open("parameters.toml", "w", encoding="utf-8") as file:
        file.write(d.as_string())
