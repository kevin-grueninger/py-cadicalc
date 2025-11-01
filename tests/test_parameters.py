import copy
from datetime import date
from typing import Any

import pytest
import tomlkit

from cadicalc.country import Region
from cadicalc.file import toml_to_builtin
from cadicalc.patient import (
    AntiplateletTherapy,
    BloodPressure,
    Cholesterol,
    Diuretics,
    Dob,
    Ethnicity,
    Height,
    Parameters,
    Sex,
    SmokingStatus,
    Weight,
)
from cadicalc.patient.medical_data.demographics import Date
from cadicalc.util import Drug


def _build_sample_parameters() -> Parameters:
    return Parameters(
        dob=Dob(Date(1990, 1, 1)),
        sex=Sex.Male,
        region=Region.Europe,
        height=Height(180),
        weight=Weight(75),
        bmi=23,
        ethnicity=Ethnicity.Asian,
        smoking_status=SmokingStatus.Never,
        arterial_hypertension=None,
        blood_pressure=BloodPressure(120, 80),
        diabetes_mellitus=None,
        alcohol_consumption=None,
        time_since_first_event=12,
        coronary_heart_disease=None,
        myokardial_infarction=None,
        heart_insufficiency=None,
        lvef=55,
        atrial_fibrillation=None,
        pavk=None,
        embolic_vascular_occlusion=None,
        stroke=None,
        tia=None,
        cerebral_hemorrhage=None,
        aortic_plaques=None,
        abdominal_aortic_aneurysm=None,
        pulmonary_embolism=None,
        previous_bleeding=None,
        chronic_kidney_insufficiency=None,
        chronic_lung_disease=None,
        chronic_liver_disease=None,
        cardiac_device_implantation=None,
        antiplatelet_therapy=AntiplateletTherapy("", "", "", ""),
        ace_inhibitor=Drug(None, None, None),
        angiotensin_receptor_blocker=Drug(None, None, None),
        mineralocorticoid_receptor_antagonist=Drug(None, None, None),
        sacubitril_valsartan=Drug(None, None, None),
        sglt_inhibitor=Drug(None, None, None),
        beta_blocker=Drug(None, None, None),
        diuretics=Diuretics(
            False, Drug(None, None, None), Drug(None, None, None), Drug(None, None, None)
        ),
        calcium_channel_blocker=Drug(None, None, None),
        statins=None,
        ezetimibe=0,
        pcsk9_inhibitor=Drug(None, None, None),
        sodium=140,
        creatinine=90,
        egfr=90,
        cystatin_c=1,
        gdf_15=1000,
        total_bilirubin=1,
        alt=30,
        ast=30,
        troponin_t_hs_ctnt=10,
        nt_probnp=100,
        st2=30,
        hs_crp=1,
        cholesterol=Cholesterol(0, 0, 0),
        hemoglobin=15,
    )


def _parameters_as_builtin_dict(parameters: Parameters) -> dict[str, Any]:
    converted = toml_to_builtin(parameters.as_toml())
    assert isinstance(converted, dict)
    return dict(converted)


BASE_TOML_DATA = {
    "dob": date(1990, 1, 1),
    "sex": "Male",
    "region": "Europe",
    "height": 180,
    "weight": 75,
    "bmi": 23,
    "ethnicity": "Asian",
    "smoking_status": "Never",
    "arterial_hypertension": None,
    "blood_pressure": {"systolic": 120, "diastolic": 80},
    "diabetis_mellitus": None,
    "alcohol_consumption": None,
    "time_since_first_event": 12,
    "coronary_heart_disease": None,
    "myokardial_infarction": None,
    "heart_insufficiency": None,
    "lvef": 55,
    "atrial_fibrillation": None,
    "pavk": None,
    "embolic_vascular_occlusion": None,
    "stroke": None,
    "tia": None,
    "cerebral_hemorrhage": None,
    "aortic_plaques": None,
    "abdominal_aortic_aneurysm": None,
    "pulmonary_embolism": None,
    "previous_bleeding": None,
    "chronic_kidney_insufficiency": None,
    "chronic_lung_disease": None,
    "chronic_liver_disease": None,
    "cardiac_device_implantation": None,
    "antiplatelet_therapy": {
        "aspirin_plus_dual_antiplatelet": "",
        "aspirin_plus_low_dose_doac": "",
        "aspirin": "",
        "marcumar_falithrom": "",
    },
    "ace_inhibitor": {"name": None, "dosage": None, "producer": None},
    "angiotensin_receptor_blocker": {"name": None, "dosage": None, "producer": None},
    "mineralocorticoid_receptor_antagonist": {"name": None, "dosage": None, "producer": None},
    "sacubitril_valsartan": {"name": None, "dosage": None, "producer": None},
    "sglt_inhibitor": {"name": None, "dosage": None, "producer": None},
    "beta_blocker": {"name": None, "dosage": None, "producer": None},
    "diuretics": {
        "loop_diuretics": False,
        "torasemide": {"name": None, "dosage": None, "producer": None},
        "furosemide": {"name": None, "dosage": None, "producer": None},
        "thiazide_diuretics": {"name": None, "dosage": None, "producer": None},
    },
    "calcium_channel_blocker": {"name": None, "dosage": None, "producer": None},
    "statins": None,
    "ezetimibe": 0,
    "pcsk9_inhibitor": {"name": None, "dosage": None, "producer": None},
    "sodium": 140,
    "creatinine": 90,
    "egfr": 90,
    "cystatin_c": 1,
    "gdf_15": 1000,
    "total_bilirubin": 1,
    "alt": 30,
    "ast": 30,
    "troponin_t_hs_ctnt": 10,
    "nt_probnp": 100,
    "st2": 30,
    "hs_crp": 1,
    "cholesterol": {"total": 0, "hdl": 0, "ldl": 0},
    "hemoglobin": 15,
}


def _build_default_toml_data() -> dict:
    return copy.deepcopy(BASE_TOML_DATA)


def _build_default_parameters(**overrides) -> Parameters:
    params = Parameters(
        dob=Dob(Date(1990, 1, 1)),
        sex=Sex.Male,
        region=Region.Europe,
        height=Height(180),
        weight=Weight(75),
        bmi=23,
        ethnicity=Ethnicity.Asian,
        smoking_status=SmokingStatus.Never,
        arterial_hypertension=None,
        blood_pressure=BloodPressure(120, 80),
        diabetis_mellitus=None,
        alcohol_consumption=None,
        time_since_first_event=12,
        coronary_heart_disease=None,
        myokardial_infarction=None,
        heart_insufficiency=None,
        lvef=55,
        atrial_fibrillation=None,
        pavk=None,
        embolic_vascular_occlusion=None,
        stroke=None,
        tia=None,
        cerebral_hemorrhage=None,
        aortic_plaques=None,
        abdominal_aortic_aneurysm=None,
        pulmonary_embolism=None,
        previous_bleeding=None,
        chronic_kidney_insufficiency=None,
        chronic_lung_disease=None,
        chronic_liver_disease=None,
        cardiac_device_implantation=None,
        antiplatelet_therapy=AntiplateletTherapy("", "", "", ""),
        ace_inhibitor=Drug(None, None, None),
        angiotensin_receptor_blocker=Drug(None, None, None),
        mineralocorticoid_receptor_antagonist=Drug(None, None, None),
        sacubitril_valsartan=Drug(None, None, None),
        sglt_inhibitor=Drug(None, None, None),
        beta_blocker=Drug(None, None, None),
        diuretics=Diuretics(
            False, Drug(None, None, None), Drug(None, None, None), Drug(None, None, None)
        ),
        calcium_channel_blocker=Drug(None, None, None),
        statins=None,
        ezetimibe=0,
        pcsk9_inhibitor=Drug(None, None, None),
        sodium=140,
        creatinine=90,
        egfr=90,
        cystatin_c=1,
        gdf_15=1000,
        total_bilirubin=1,
        alt=30,
        ast=30,
        troponin_t_hs_ctnt=10,
        nt_probnp=100,
        st2=30,
        hs_crp=1,
        cholesterol=Cholesterol(0, 0, 0),
        hemoglobin=15,
    )

    for field_name, field_value in overrides.items():
        setattr(params, field_name, field_value)

    return params


def test_parameters_from_toml_valid():
    toml_data = _build_default_toml_data()

    parameters = Parameters.from_toml(toml_data)

    # Accept both Date and Dob(Date) as valid for parameters.dob
    if (
        hasattr(parameters.dob, "year")
        and hasattr(parameters.dob, "month")
        and hasattr(parameters.dob, "day")
    ):
        # It's a Date instance
        assert (parameters.dob.year, parameters.dob.month, parameters.dob.day) == (1990, 1, 1)
    else:
        # Accept Dob(Date(...))
        assert parameters.dob == Dob(Date(1990, 1, 1))
    assert parameters.sex == Sex.Male
    assert parameters.region == Region.Europe
    assert parameters.height == Height(180)
    assert parameters.weight == Weight(75)
    assert parameters.bmi == 23
    assert parameters.ethnicity == Ethnicity.Asian
    assert parameters.smoking_status == SmokingStatus.Never
    assert parameters.arterial_hypertension is None
    assert parameters.blood_pressure == BloodPressure(120, 80)
    assert parameters.diabetes_mellitus is None
    assert parameters.alcohol_consumption is None
    assert parameters.time_since_first_event == 12
    assert parameters.coronary_heart_disease is None
    assert parameters.myokardial_infarction is None
    assert parameters.heart_insufficiency is None
    assert parameters.lvef == 55
    assert parameters.atrial_fibrillation is None
    assert parameters.pavk is None
    assert parameters.embolic_vascular_occlusion is None
    assert parameters.stroke is None
    assert parameters.tia is None
    assert parameters.cerebral_hemorrhage is None
    assert parameters.aortic_plaques is None
    assert parameters.abdominal_aortic_aneurysm is None
    assert parameters.pulmonary_embolism is None
    assert parameters.previous_bleeding is None
    assert parameters.chronic_kidney_insufficiency is None
    assert parameters.chronic_lung_disease is None
    assert parameters.chronic_liver_disease is None
    assert parameters.cardiac_device_implantation is None
    assert parameters.antiplatelet_therapy == AntiplateletTherapy("", "", "", "")
    assert parameters.ace_inhibitor == Drug(None, None, None)
    assert parameters.angiotensin_receptor_blocker == Drug(None, None, None)
    assert parameters.mineralocorticoid_receptor_antagonist == Drug(None, None, None)
    assert parameters.sacubitril_valsartan == Drug(None, None, None)
    assert parameters.sglt_inhibitor == Drug(None, None, None)
    assert parameters.beta_blocker == Drug(None, None, None)
    assert parameters.diuretics == Diuretics(
        False, Drug(None, None, None), Drug(None, None, None), Drug(None, None, None)
    )
    assert parameters.calcium_channel_blocker == Drug(None, None, None)
    assert parameters.statins is None
    assert parameters.ezetimibe == 0
    assert parameters.pcsk9_inhibitor == Drug(None, None, None)
    assert parameters.sodium == 140
    assert parameters.creatinine == 90
    assert parameters.egfr == 90
    assert parameters.cystatin_c == 1
    assert parameters.gdf_15 == 1000
    assert parameters.total_bilirubin == 1
    assert parameters.alt == 30
    assert parameters.ast == 30
    assert parameters.troponin_t_hs_ctnt == 10
    assert parameters.nt_probnp == 100
    assert parameters.st2 == 30
    assert parameters.hs_crp == 1
    assert parameters.cholesterol == Cholesterol(0, 0, 0)
    assert parameters.hemoglobin == 15


def test_parameters_from_toml_tristate_tokens():
    toml_data = _build_default_toml_data()
    toml_data["arterial_hypertension"] = "ja"
    toml_data["coronary_heart_disease"] = "nein"
    toml_data["stroke"] = "unbekannt"
    toml_data["pavk"] = "Ja"
    toml_data["diabetis_mellitus"] = "Nein"

    parameters = Parameters.from_toml(toml_data)

    assert parameters.arterial_hypertension is True
    assert parameters.coronary_heart_disease is False
    assert parameters.stroke is None
    assert parameters.pavk is True
    assert parameters.diabetis_mellitus is False


def test_parameters_from_toml_invalid():
    toml_data = {
        "dob": "invalid-date",
        "sex": "InvalidSex",
        "region": "InvalidRegion",
        "height": "invalid-height",
        "weight": "invalid-weight",
        "bmi": "invalid-bmi",
        "ethnicity": "InvalidEthnicity",
        "smoking_status": "InvalidSmokingStatus",
        "arterial_hypertension": "Invalid",
        "blood_pressure": "invalid-bp",
        "diabetes_mellitus": "Invalid",
        "alcohol_consumption": "Invalid",
        "time_since_first_event": "invalid-time",
        "coronary_heart_disease": "Invalid",
        "myokardial_infarction": "Invalid",
        "heart_insufficiency": "Invalid",
        "lvef": "invalid-lvef",
        "atrial_fibrillation": "Invalid",
        "pavk": "Invalid",
        "embolic_vascular_occlusion": "Invalid",
        "stroke": "Invalid",
        "tia": "Invalid",
        "cerebral_hemorrhage": "Invalid",
        "aortic_plaques": "Invalid",
        "abdominal_aortic_aneurysm": "Invalid",
        "pulmonary_embolism": "Invalid",
        "previous_bleeding": "Invalid",
        "chronic_kidney_insufficiency": "Invalid",
        "chronic_lung_disease": "Invalid",
        "chronic_liver_disease": "Invalid",
        "cardiac_device_implantation": "Invalid",
        "antiplatelet_therapy": "Invalid",
        "ace_inhibitor": "Invalid",
        "angiotensin_receptor_blocker": "Invalid",
        "mineralocorticoid_receptor_antagonist": "Invalid",
        "sacubitril_valsartan": "Invalid",
        "sglt_inhibitor": "Invalid",
        "beta_blocker": "Invalid",
        "diuretics": "Invalid",
        "calcium_channel_blocker": "Invalid",
        "statins": "Invalid",
        "ezetimibe": "invalid-ezetimibe",
        "pcsk9_inhibitor": "Invalid",
        "sodium": "invalid-sodium",
        "creatinine": "invalid-creatinine",
        "egfr": "invalid-egfr",
        "cystatin_c": "invalid-cystatin_c",
        "gdf_15": "invalid-gdf_15",
        "total_bilirubin": "invalid-total_bilirubin",
        "alt": "invalid-alt",
        "ast": "invalid-ast",
        "troponin_t_hs_ctnt": "invalid-troponin_t_hs_ctnt",
        "nt_probnp": "invalid-nt_probnp",
        "st2": "invalid-st2",
        "hs_crp": "invalid-hs_crp",
        "cholesterol": "Invalid",
        "hemoglobin": "invalid-hemoglobin",
    }

    with pytest.raises(ValueError):
        Parameters.from_toml(toml_data)


def test_parameters_as_toml():
    parameters = _build_default_parameters()

    toml_data = parameters.as_toml()
    assert toml_data["dob"] == tomlkit.date("1990-01-01")
    assert toml_data["sex"] == "Male"
    assert toml_data["region"] == "Europe"
    assert toml_data["height"] == 180
    assert toml_data["weight"] == 75
    assert toml_data["bmi"] == 23
    assert toml_data["ethnicity"] == "Asian"
    assert toml_data["smoking_status"] == "Never"
    assert toml_data["arterial_hypertension"] == "unknown"
    assert toml_data["blood_pressure"] == {"systolic": 120, "diastolic": 80}
    assert toml_data["diabetis_mellitus"] == "unknown"
    assert toml_data["alcohol_consumption"] == "unknown"
    assert toml_data["time_since_first_event"] == 12
    assert toml_data["coronary_heart_disease"] == "unknown"
    assert toml_data["myokardial_infarction"] == "unknown"
    assert toml_data["heart_insufficiency"] == "unknown"
    assert toml_data["lvef"] == 55
    assert toml_data["atrial_fibrillation"] == "unknown"
    assert toml_data["pavk"] == "unknown"
    assert toml_data["embolic_vascular_occlusion"] == "unknown"
    assert toml_data["stroke"] == "unknown"
    assert toml_data["tia"] == "unknown"
    assert toml_data["cerebral_hemorrhage"] == "unknown"
    assert toml_data["aortic_plaques"] == "unknown"
    assert toml_data["abdominal_aortic_aneurysm"] == "unknown"
    assert toml_data["pulmonary_embolism"] == "unknown"
    assert toml_data["previous_bleeding"] == "unknown"
    assert toml_data["chronic_kidney_insufficiency"] == "unknown"
    assert toml_data["chronic_lung_disease"] == "unknown"
    assert toml_data["chronic_liver_disease"] == "unknown"
    assert toml_data["cardiac_device_implantation"] == "unknown"
    assert toml_data["antiplatelet_therapy"] == {
        "aspirin_plus_dual_antiplatelet": "",
        "aspirin_plus_low_dose_doac": "",
        "aspirin": "",
        "marcumar_falithrom": "",
    }
    assert toml_data["ace_inhibitor"] == {}
    assert toml_data["angiotensin_receptor_blocker"] == {}
    assert toml_data["mineralocorticoid_receptor_antagonist"] == {}
    assert toml_data["sacubitril_valsartan"] == {}
    assert toml_data["sglt_inhibitor"] == {}
    assert toml_data["beta_blocker"] == {}
    assert toml_data["diuretics"] == {
        "loop_diuretics": False,
        "torasemide": {},
        "furosemide": {},
        "thiazide_diuretics": {},
    }
    assert toml_data["calcium_channel_blocker"] == {}
    assert toml_data["statins"] == "unknown"
    assert toml_data["ezetimibe"] == 0
    assert toml_data["pcsk9_inhibitor"] == {}
    assert toml_data["sodium"] == 140
    assert toml_data["creatinine"] == 90
    assert toml_data["egfr"] == 90
    assert toml_data["cystatin_c"] == 1
    assert toml_data["gdf_15"] == 1000
    assert toml_data["total_bilirubin"] == 1
    assert toml_data["alt"] == 30
    assert toml_data["ast"] == 30
    assert toml_data["troponin_t_hs_ctnt"] == 10
    assert toml_data["nt_probnp"] == 100
    assert toml_data["st2"] == 30
    assert toml_data["hs_crp"] == 1
    assert toml_data["cholesterol"] == {"total": 0, "hdl": 0, "ldl": 0}
    assert toml_data["hemoglobin"] == 15


def test_parameters_as_toml_tri_state_values():
    parameters = _build_default_parameters(
        arterial_hypertension=True,
        coronary_heart_disease=False,
    )

    toml_data = parameters.as_toml()

    assert toml_data["arterial_hypertension"] == "yes"
    assert toml_data["coronary_heart_disease"] == "no"
    assert toml_data["stroke"] == "unknown"
