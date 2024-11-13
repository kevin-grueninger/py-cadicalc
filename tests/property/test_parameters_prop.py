from datetime import date, timedelta

import pytest
from hypothesis import given
from hypothesis import strategies as st

from cadicalc import medical_data, util

"""Test module for Parameters and medical data classes."""


# Strategy for generating valid dates within a reasonable range
@st.composite
def dates_strategy(draw):
    min_date = date(1900, 1, 1)
    max_date = date.today()
    days = draw(st.integers(min_value=0, max_value=(max_date - min_date).days))
    return min_date + timedelta(days=days)


# Strategy for blood pressure values
@st.composite
def blood_pressure_strategy(draw):
    systolic = draw(st.integers(min_value=60, max_value=300))
    diastolic = draw(st.integers(min_value=40, max_value=200))
    return medical_data.BloodPressure(systolic=systolic, diastolic=diastolic)


# Strategy for generating valid antiplatelet therapy data
@st.composite
def antiplatelet_therapy_strategy(draw):
    options = ["yes", "no", "unknown"]
    return medical_data.AntiplateletTherapy(
        aspirin_plus_dual_antiplatelet=draw(st.sampled_from(options)),
        aspirin_plus_low_dose_doac=draw(st.sampled_from(options)),
        aspirin=draw(st.sampled_from(options)),
        marcumar_falithrom=draw(st.sampled_from(options)),
    )


# Strategy for Concentration instances
@st.composite
def concentration_strategy(draw):
    return util.Concentration(
        unit=draw(st.sampled_from([u for u in util.DosageUnitName])),
        time=draw(st.sampled_from([t for t in util.TimeInterval])),
    )


# Strategy for Dosage instances
@st.composite
def dosage_strategy(draw):
    return util.Dosage(
        concentration=draw(concentration_strategy()),
        amount=draw(st.integers(min_value=1, max_value=1000)),
    )


# Strategy for Drug instances
@st.composite
def drug_strategy(draw):
    return util.Drug(
        name=draw(st.one_of(st.none(), st.text(min_size=1))),
        dosage=draw(st.one_of(st.none(), dosage_strategy())),
        producer=draw(st.one_of(st.none(), st.text(min_size=1))),
    )


# Strategy for Diuretics
@st.composite
def diuretics_strategy(draw):
    return medical_data.Diuretics(
        loop_diuretics=draw(st.booleans()),
        torasemide=draw(drug_strategy()),
        furosemide=draw(drug_strategy()),
        thiazide_diuretics=draw(drug_strategy()),
    )


@pytest.mark.parametrize(
    "sex", [medical_data.Sex.Male, medical_data.Sex.Female, medical_data.Sex.Other]
)
def test_sex_enum(sex):
    """Test Sex enum values and conversion."""
    assert isinstance(sex, medical_data.Sex)
    assert sex.as_toml() in ["Male", "Female", "Other"]


@given(blood_pressure_strategy())
def test_blood_pressure(bp):
    """Test BloodPressure class."""
    assert isinstance(bp, medical_data.BloodPressure)
    assert isinstance(bp.systolic, int)
    assert isinstance(bp.diastolic, int)

    # Test toml conversion
    toml_data = bp.as_toml()
    reconstructed = medical_data.BloodPressure.from_toml(toml_data)
    assert reconstructed.systolic == bp.systolic
    assert reconstructed.diastolic == bp.diastolic


@given(antiplatelet_therapy_strategy())
def test_antiplatelet_therapy(therapy):
    """Test AntiplateletTherapy class."""
    assert isinstance(therapy, medical_data.AntiplateletTherapy)

    # Test toml conversion
    toml_data = therapy.as_toml()
    reconstructed = medical_data.AntiplateletTherapy.from_toml(toml_data)
    assert reconstructed.aspirin == therapy.aspirin
    assert reconstructed.aspirin_plus_dual_antiplatelet == therapy.aspirin_plus_dual_antiplatelet


@given(diuretics_strategy())
def test_diuretics(diuretics):
    """Test Diuretics class."""
    assert isinstance(diuretics, medical_data.Diuretics)

    # Test toml conversion
    toml_data = diuretics.as_toml()
    reconstructed = medical_data.Diuretics.from_toml(toml_data)
    assert reconstructed.loop_diuretics == diuretics.loop_diuretics
    assert reconstructed.torasemide.dosage == diuretics.torasemide.dosage


def test_heart_insufficiency():
    """Test HeartInsufficiency class."""
    hi = medical_data.HeartInsufficiency(
        first_diagnosis=date.today(),
        treatment_in_hospital=util.MaybeUnknown(True),
        nyha_stage=medical_data.HeartInsufficiency.NyhaStage.StageII,
    )

    # Test toml conversion
    toml_data = hi.as_toml()
    reconstructed = medical_data.HeartInsufficiency.from_toml(toml_data)
    assert reconstructed.nyha_stage == hi.nyha_stage
    assert reconstructed.treatment_in_hospital.data == hi.treatment_in_hospital.data


@given(st.integers(min_value=0, max_value=100))
def test_lvef(lvef):
    """Test lvef (left ventricular ejection fraction)."""
    assert isinstance(lvef, int)
    assert 0 <= lvef <= 100


@given(st.one_of(st.none(), st.booleans()))
def test_maybe_unknown_boolean_fields(value):
    """Test MaybeUnknown boolean fields."""
    maybe_unknown = util.MaybeUnknown(value)
    assert isinstance(maybe_unknown, util.MaybeUnknown)
    if value is not None:
        assert isinstance(maybe_unknown.data, bool)


@given(st.integers(min_value=0, max_value=1000))
def test_ezetimibe(value):
    """Test ezetimibe dosage."""
    assert isinstance(value, int)
    assert value >= 0


@given(drug_strategy())
def test_drug_fields(drug):
    """Test drug-related fields."""
    assert isinstance(drug, util.Drug)

    # Test toml conversion
    toml_data = drug.as_toml()
    reconstructed = util.Drug.from_toml(toml_data)

    if drug.name is not None:
        assert reconstructed.name == drug.name
    if drug.dosage is not None:
        assert reconstructed.dosage.amount == drug.dosage.amount
        assert reconstructed.dosage.concentration.unit == drug.dosage.concentration.unit
    if drug.producer is not None:
        assert reconstructed.producer == drug.producer
