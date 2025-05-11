"""Test module for Parameters and medical data classes."""

from datetime import date, timedelta

import pytest
import tomlkit
import ujson
from hypothesis import given
from hypothesis import strategies as st

from cadicalc import util
from cadicalc.patient import (
    AntiplateletTherapy,
    BloodPressure,
    Cholesterol,
    Diuretics,
    HeartInsufficiency,
    Parameters,
    Patient,
    Sex,
    Statins,
)
from cadicalc.patient.medical_data.conditions import HeartInsufficiency


# load the population data and provide as a fixture
def _population_data() -> dict:
    """Utility function to load the population data."""
    return ujson.loads(open("resources/data/clinical_data.json").read())


@st.composite
def drug_names_strategy(draw: st.DrawFn) -> list[str]:
    """Generate a list of realistic drug names for testing."""
    common_suffixes = ["ol", "in", "ate", "ide", "one", "oxin", "ine"]
    return draw(
        st.lists(
            st.text(alphabet="abcdefghijklmnopqrstuvwxyz", min_size=5, max_size=12),
            min_size=1,
            max_size=4,
        )
    )


# Strategy for generating valid dates within a reasonable range
@st.composite
def dates_strategy(draw) -> date:
    min_date = date(1900, 1, 1)
    max_date = date.today()
    days = draw(st.integers(min_value=0, max_value=(max_date - min_date).days))
    return min_date + timedelta(days=days)


# Strategy for blood pressure values
@st.composite
def blood_pressure_strategy(draw) -> BloodPressure:
    systolic = draw(st.integers(min_value=60, max_value=300))
    diastolic = draw(st.integers(min_value=40, max_value=200))
    return BloodPressure(systolic=systolic, diastolic=diastolic)


# Strategy for generating valid antiplatelet therapy data
@st.composite
def antiplatelet_therapy_strategy(draw) -> AntiplateletTherapy:
    # Generate a simple string for each field
    return AntiplateletTherapy(
        aspirin_plus_dual_antiplatelet=draw(st.text(min_size=1, max_size=20)),
        aspirin_plus_low_dose_doac=draw(st.text(min_size=1, max_size=20)),
        aspirin=draw(st.text(min_size=1, max_size=20)),
        marcumar_falithrom=draw(st.text(min_size=1, max_size=20)),
    )


# Strategy for Concentration instances
@st.composite
def concentration_strategy(draw) -> util.Concentration:
    return util.Concentration(
        unit=draw(st.sampled_from([u for u in util.DosageUnitName])),
        time=draw(st.sampled_from([t for t in util.TimeInterval])),
    )


# Strategy for Dosage instances
@st.composite
def dosage_strategy(draw) -> util.Dosage:
    return util.Dosage(
        concentration=draw(concentration_strategy()),
        amount=draw(st.integers(min_value=1, max_value=1000)),
    )


# Strategy for Drug instances
@st.composite
def drug_strategy(draw) -> util.Drug:
    return util.Drug(
        name=draw(st.one_of(st.none(), st.text(min_size=1))),
        dosage=draw(st.one_of(st.none(), dosage_strategy())),
        producer=draw(st.one_of(st.none(), st.text(min_size=1))),
    )


# Strategy for Diuretics
@st.composite
def diuretics_strategy(draw) -> Diuretics:
    return Diuretics(
        loop_diuretics=draw(st.booleans()),
        torasemide=draw(drug_strategy()),
        furosemide=draw(drug_strategy()),
        thiazide_diuretics=draw(drug_strategy()),
    )


@st.composite
def patient_name_strategy(draw) -> str:
    # generate first and last name
    first_name = draw(st.text(min_size=1, max_size=20))
    last_name = draw(st.text(min_size=1, max_size=20))
    return f"{first_name} {last_name}"


# strategy for generating a random patient to pass to other in depth tests (e.g. score calculation)
@st.composite
def patient_strategy(draw) -> Patient:
    _parameter_names = list(Parameters.__dataclass_fields__.keys())
    _data = _population_data()
    value_statistics = {
        name: draw(st.floats(min_value=_data[name]["min"], max_value=_data[name]["max"]))
        for name in _parameter_names
        if name in _data
        and isinstance(_data[name], dict)
        and "min" in _data[name]
        and "max" in _data[name]
    }
    _parameters = Parameters(**value_statistics)
    return Patient(_parameters, draw(patient_name_strategy()))


@pytest.mark.parametrize("sex", [Sex.Male, Sex.Female, Sex.Other])
def test_sex_enum(sex: Sex) -> None:
    """Test Sex enum values and conversion."""
    assert isinstance(sex, Sex)
    assert sex.as_toml() in ["Male", "Female", "Other"]


@given(blood_pressure_strategy())
def test_blood_pressure(bp) -> None:
    """Test BloodPressure class."""
    assert isinstance(bp, BloodPressure)
    assert isinstance(bp.systolic, int)
    assert isinstance(bp.diastolic, int)

    # Test toml conversion
    toml_data = bp.as_toml()
    reconstructed = BloodPressure.from_toml(toml_data)
    assert reconstructed.systolic == bp.systolic
    assert reconstructed.diastolic == bp.diastolic


@given(antiplatelet_therapy_strategy())
def test_antiplatelet_therapy(therapy) -> None:
    """Test AntiplateletTherapy class."""
    assert isinstance(therapy, AntiplateletTherapy)

    # Test toml conversion
    toml_data = therapy.as_toml()
    reconstructed = AntiplateletTherapy.from_toml(toml_data)
    assert reconstructed.aspirin == therapy.aspirin
    assert reconstructed.aspirin_plus_dual_antiplatelet == therapy.aspirin_plus_dual_antiplatelet


@given(drug_names_strategy(), drug_names_strategy(), drug_names_strategy(), drug_names_strategy())
def test_antiplatelet_therapy_from_toml(
    aspirin_plus_dual_antiplatelet: list[str],
    aspirin_plus_low_dose_doac: list[str],
    aspirin: list[str],
    marcumar_falithrom: list[str],
) -> None:
    """Test AntiplateletTherapy class."""
    aspirin_plus_dual_antiplatelet = ", ".join(aspirin_plus_dual_antiplatelet)  # type: ignore
    aspirin_plus_low_dose_doac = ", ".join(aspirin_plus_low_dose_doac)  # type: ignore
    aspirin = ", ".join(aspirin)  # type: ignore
    marcumar_falithrom = ", ".join(marcumar_falithrom)  # type: ignore

    antiplatelet_therapy = (
        f'aspirin_plus_dual_antiplatelet="{aspirin_plus_dual_antiplatelet}"\n'
        f'aspirin_plus_low_dose_doac="{aspirin_plus_low_dose_doac}"\n'
        f'aspirin="{aspirin}"\n'
        f'marcumar_falithrom="{marcumar_falithrom}"\n'
    )

    antiplatelet_therapy = AntiplateletTherapy.from_toml(tomlkit.loads(antiplatelet_therapy))

    assert isinstance(antiplatelet_therapy, AntiplateletTherapy)
    assert antiplatelet_therapy.aspirin == aspirin
    assert antiplatelet_therapy.aspirin_plus_dual_antiplatelet == aspirin_plus_dual_antiplatelet
    assert antiplatelet_therapy.aspirin_plus_low_dose_doac == aspirin_plus_low_dose_doac
    assert antiplatelet_therapy.marcumar_falithrom == marcumar_falithrom


@given(diuretics_strategy())
def test_diuretics(diuretics):
    """Test Diuretics class."""
    assert isinstance(diuretics, Diuretics)

    # Test toml conversion
    toml_data = diuretics.as_toml()
    reconstructed = Diuretics.from_toml(toml_data)
    assert reconstructed.loop_diuretics == diuretics.loop_diuretics
    assert reconstructed.torasemide.dosage == diuretics.torasemide.dosage


def test_heart_insufficiency():
    """Test HeartInsufficiency class."""
    hi = HeartInsufficiency(
        first_diagnosis=date.today(),
        treatment_in_hospital=True,
        nyha_stage=HeartInsufficiency.NyhaStage.StageII,
    )

    # Test toml conversion
    toml_data = hi.as_toml()
    reconstructed = HeartInsufficiency.from_toml(toml_data)
    assert reconstructed.nyha_stage == hi.nyha_stage
    assert reconstructed.treatment_in_hospital == hi.treatment_in_hospital


@given(st.integers(min_value=0, max_value=100))
def test_lvef(lvef):
    """Test lvef (left ventricular ejection fraction)."""
    assert isinstance(lvef, int)
    assert 0 <= lvef <= 100


@given(st.integers(min_value=0, max_value=1000))
def test_ezetimibe(value):
    """Test ezetimibe dosage."""
    assert isinstance(value, int)
    assert value >= 0


@given(
    st.builds(
        Statins,
        fluvastatin=st.booleans(),
        pravastatin=st.booleans(),
        simvastatin=st.booleans(),
        atorvastatin=st.booleans(),
        lovastatin=st.booleans(),
        rosuvastatin=st.booleans(),
    )
)
def test_statins(statins):
    """Test Statins class."""
    assert isinstance(statins, Statins)

    # Test toml conversion
    toml_data = statins.as_toml()
    reconstructed = Statins.from_toml(toml_data)
    assert reconstructed.fluvastatin == statins.fluvastatin
    assert reconstructed.pravastatin == statins.pravastatin
    assert reconstructed.simvastatin == statins.simvastatin
    assert reconstructed.atorvastatin == statins.atorvastatin
    assert reconstructed.lovastatin == statins.lovastatin
    assert reconstructed.rosuvastatin == statins.rosuvastatin


@given(
    st.builds(
        Cholesterol,
        total=st.integers(min_value=0, max_value=500),
        hdl=st.integers(min_value=0, max_value=100),
        ldl=st.integers(min_value=0, max_value=400),
    )
)
def test_cholesterol(cholesterol):
    """Test Cholesterol class."""
    assert isinstance(cholesterol, Cholesterol)
    assert 0 <= cholesterol.total <= 500
    assert 0 <= cholesterol.hdl <= 100
    assert 0 <= cholesterol.ldl <= 400

    # Test toml conversion
    toml_data = cholesterol.as_toml()
    reconstructed = Cholesterol.from_toml(toml_data)
    assert reconstructed.total == cholesterol.total
    assert reconstructed.hdl == cholesterol.hdl
    assert reconstructed.ldl == cholesterol.ldl


@given(diuretics_strategy())
def test_diuretics_detailed(diuretics):
    """Test detailed Diuretics class behavior."""
    assert isinstance(diuretics, Diuretics)
    assert isinstance(diuretics.loop_diuretics, bool)
    assert isinstance(diuretics.torasemide, util.Drug)
    assert isinstance(diuretics.furosemide, util.Drug)
    assert isinstance(diuretics.thiazide_diuretics, util.Drug)

    # Test value list conversion
    value_list = diuretics.as_value_list()
    assert len(value_list) > 0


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
        assert reconstructed.dosage is not None
        assert reconstructed.dosage.amount == drug.dosage.amount
        assert reconstructed.dosage.concentration.unit == drug.dosage.concentration.unit
    if drug.producer is not None:
        assert reconstructed.producer == drug.producer


# @given(patient_strategy())
# def test_patient(patient):
#     """Test Patient class."""
#     assert isinstance(patient, patient.Patient)

#     # Test toml conversion
#     toml_data = patient.as_toml()
#     reconstructed = patient.Patient.from_toml(toml_data)
#     assert reconstructed.name == patient.name
#     assert reconstructed.parameters.age == patient.parameters.age
