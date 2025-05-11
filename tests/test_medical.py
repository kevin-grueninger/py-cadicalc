from datetime import date

import pytest

from cadicalc.patient import (
    AntiplateletTherapy,
    BloodPressure,
    Cholesterol,
    Diuretics,
    Dob,
    EmbolicVascularOcclusion,
    Ethnicity,
    HeartInsufficiency,
    Sex,
    SmokingStatus,
    Statins,
)
from cadicalc.patient.medical_data.demographics import Date
from cadicalc.util import Drug


def test_blood_pressure_toml_serialization():
    bp = BloodPressure(120, 80)
    toml_data = bp.as_toml()
    assert toml_data["systolic"] == 120
    assert toml_data["diastolic"] == 80

    # Test deserialization
    reconstructed = BloodPressure.from_toml({"systolic": 120, "diastolic": 80})
    assert reconstructed.systolic == bp.systolic
    assert reconstructed.diastolic == bp.diastolic


def test_antiplatelet_therapy_toml_serialization():
    therapy = AntiplateletTherapy(
        aspirin_plus_dual_antiplatelet="yes",
        aspirin_plus_low_dose_doac="no",
        aspirin="yes",
        marcumar_falithrom="no",
    )
    toml_data = therapy.as_toml()
    reconstructed = AntiplateletTherapy.from_toml(toml_data)
    assert reconstructed == therapy


def test_diuretics_toml_serialization():
    drug = Drug("Test Drug", None, "Test Producer")
    diuretics = Diuretics(
        loop_diuretics=True, torasemide=drug, furosemide=drug, thiazide_diuretics=drug
    )
    toml_data = diuretics.as_toml()
    reconstructed = Diuretics.from_toml(toml_data)
    assert reconstructed.loop_diuretics == diuretics.loop_diuretics


def test_heart_insufficiency_toml_serialization():
    hi = HeartInsufficiency(
        first_diagnosis=date(2020, 1, 1),
        treatment_in_hospital=True,
        nyha_stage=HeartInsufficiency.NyhaStage.StageII,
    )
    toml_data = hi.as_toml()
    reconstructed = HeartInsufficiency.from_toml(toml_data)
    assert reconstructed.first_diagnosis == hi.first_diagnosis
    assert reconstructed.nyha_stage == hi.nyha_stage


def test_embolic_vascular_occlusion_toml_serialization():
    evo = EmbolicVascularOcclusion(peripheral=True, cerebro_vascular=False)
    toml_data = evo.as_toml()
    reconstructed = EmbolicVascularOcclusion.from_toml(toml_data)
    assert reconstructed.peripheral == evo.peripheral
    assert reconstructed.cerebro_vascular == evo.cerebro_vascular


def test_cholesterol_toml_serialization():
    chol = Cholesterol(total=200, hdl=60, ldl=140)
    toml_data = chol.as_toml()
    reconstructed = Cholesterol.from_toml(toml_data)
    assert reconstructed == chol


def test_statins_toml_serialization():
    statins = Statins(
        fluvastatin=True,
        pravastatin=False,
        simvastatin=True,
        atorvastatin=False,
        lovastatin=True,
        rosuvastatin=False,
    )
    toml_data = statins.as_toml()
    reconstructed = Statins.from_toml(toml_data)
    assert reconstructed == statins


def test_sex_toml_serialization():
    sex = Sex.Male
    assert sex.as_toml() == "Male"


def test_smoking_status_toml_serialization():
    status = SmokingStatus.Former
    assert status.as_toml() == "Former"


def test_dob_toml_serialization():
    dob = Dob(Date(1990, 1, 1))
    toml_data = dob.as_toml() if hasattr(dob, "as_toml") else dob.__supertype__.as_toml(dob)
    assert toml_data == "1990-01-01"

    # Test deserialization by creating new date object
    reconstructed_date = Date.from_string(toml_data)
    reconstructed = Dob(reconstructed_date)
    assert (hasattr(reconstructed, "year") and reconstructed.year == 1990) or reconstructed == dob


def test_ethnicity_toml_serialization():
    # Get a valid ethnicity from the enum
    ethnicity = Ethnicity.European
    toml_data = ethnicity.as_toml()

    # Test deserialization
    reconstructed = Ethnicity.from_toml(toml_data)
    assert reconstructed == ethnicity


def test_ethnicity_invalid_value():
    with pytest.raises(ValueError):
        Ethnicity.from_toml("NonExistentEthnicity")
