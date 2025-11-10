"""Tests for the CSV patient import functionality."""

from __future__ import annotations

import csv
from datetime import date
from pathlib import Path
from typing import Iterable

import pytest
from hypothesis import HealthCheck, given, settings
from hypothesis import strategies as st

from cadicalc.file import CSV_FIELD_DEFINITIONS, import_patients_from_csv
from cadicalc.patient import Sex, SmokingStatus
from cadicalc.patient.medical_data.conditions import HeartInsufficiency
from cadicalc.patient.medical_data.demographics import Ethnicity
from cadicalc.util import DosageUnitName, TimeInterval

# Base row covering all required columns for a successful import.
BASE_ROW: dict[str, str] = {
    "name": "John Doe",
    "date_of_birth": "1980-01-15",
    "sex": "male",
    "region": "Western Europe",
    "height": "180",
    "weight": "80",
    "bmi": "25",
    "smoking_status": "never",
    "systolic_blood_pressure": "120",
    "diastolic_blood_pressure": "80",
    "lvef": "55",
    "sodium": "140",
    "creatinine": "90",
    "egfr": "80",
    "hemoglobin": "13",
}

BOOL_OPTIONAL_FIELDS: dict[str, str] = {
    "arterial_hypertension": "arterial_hypertension",
    "diabetes_mellitus": "diabetes_mellitus",
    "alcohol_consumption": "alcohol_consumption",
    "coronary_heart_disease": "coronary_heart_disease",
    "myocardial_infarction": "myokardial_infarction",
    "atrial_fibrillation": "atrial_fibrillation",
    "peripheral_arterial_disease": "pavk",
    "stroke": "stroke",
    "tia": "tia",
    "cerebral_hemorrhage": "cerebral_hemorrhage",
    "aortic_plaques": "aortic_plaques",
    "abdominal_aortic_aneurysm": "abdominal_aortic_aneurysm",
    "pulmonary_embolism": "pulmonary_embolism",
    "previous_bleeding": "previous_bleeding",
    "chronic_kidney_insufficiency": "chronic_kidney_insufficiency",
    "chronic_lung_disease": "chronic_lung_disease",
    "chronic_liver_disease": "chronic_liver_disease",
    "cardiac_device_implantation": "cardiac_device_implantation",
}

BOOL_TOKENS: list[tuple[str, bool | None]] = [
    ("yes", True),
    ("true", True),
    ("1", True),
    ("no", False),
    ("false", False),
    ("0", False),
    ("", None),
    ("unknown", None),
]


def make_base_row(**overrides: object) -> dict[str, str]:
    """Return a CSV row populated with defaults and optional overrides."""
    row = BASE_ROW.copy()
    for key, value in overrides.items():
        if value is None:
            row[key] = ""
        else:
            row[key] = str(value)
    return row


def get_nested_attr(obj: object, path: str) -> object:
    """Retrieve a dotted attribute path from an object."""
    current = obj
    for part in path.split("."):
        current = getattr(current, part)
    return current


def _sample_value_for_converter(converter_name: str) -> str:
    """Return a representative CSV token for the given converter."""
    mapping: dict[str, str] = {
        "_parse_required_str": "Sample",
        "_parse_date": "1970-01-01",
        "_parse_sex": "female",
        "_parse_region": "Western Europe",
        "_parse_int_like": "42",
        "_parse_optional_str": "Sample Value",
        "_parse_smoking_status": "former",
        "_parse_optional_bool": "yes",
        "_parse_bool_default_false": "false",
        "_parse_months_since_event": "24",
        "_parse_optional_date": "2020-05-01",
        "_parse_optional_nyha": "III",
        "_parse_optional_drug_name": "Generic Drug",
        "_parse_optional_daily_dose": "20 mg/day",
        "_parse_optional_int": "7",
    }
    return mapping.get(converter_name, "Sample")


def build_complete_row() -> dict[str, str]:
    """Construct a CSV row that provides values for every known column."""
    ethnicity_members = list(Ethnicity.__members__.values())
    ethnicity_value = ethnicity_members[0].value if ethnicity_members else ""
    custom_values: dict[str, str] = {
        "name": "Complete Patient",
        "date_of_birth": "1975-02-05",
        "sex": "female",
        "region": "Western Europe",
        "height_cm": "170",
        "weight_kg": "68",
        "bmi": "24",
        "ethnicity": ethnicity_value,
        "smoking_status": "former",
        "arterial_hypertension": "yes",
        "systolic_blood_pressure": "130",
        "diastolic_blood_pressure": "82",
        "diabetes_mellitus": "no",
        "alcohol_consumption": "unknown",
        "months_since_first_event": "36",
        "coronary_heart_disease": "yes",
        "myocardial_infarction": "no",
        "heart_failure": "yes",
        "heart_failure_first_diagnosis": "2019-03-14",
        "heart_failure_hospital_admission_last_12_months": "yes",
        "heart_failure_nyha_stage": "III",
        "lvef_percent": "45",
        "atrial_fibrillation": "yes",
        "peripheral_arterial_disease": "no",
        "peripheral_embolic_occlusion": "no",
        "cerebrovascular_embolic_occlusion": "yes",
        "stroke": "no",
        "tia": "yes",
        "cerebral_hemorrhage": "no",
        "aortic_plaques": "yes",
        "abdominal_aortic_aneurysm": "no",
        "pulmonary_embolism": "no",
        "previous_bleeding": "no",
        "chronic_kidney_insufficiency": "yes",
        "chronic_lung_disease": "no",
        "chronic_liver_disease": "unknown",
        "cardiac_device_implantation": "yes",
        "aspirin_plus_dual_antiplatelet": "clopidogrel",
        "aspirin_plus_low_dose_doac": "apixaban",
        "aspirin": "aspirin",
        "marcumar_falithrom": "marcumar",
        "ace_inhibitor": "ramipril",
        "angiotensin_receptor_blocker": "valsartan",
        "mineralocorticoid_receptor_antagonist": "spironolactone",
        "sacubitril_valsartan": "entresto",
        "sglt2_inhibitor": "empagliflozin",
        "beta_blocker": "metoprolol",
        "loop_diuretics": "yes",
        "torasemide_mg_per_day": "40 mg/day",
        "furosemide_mg_per_day": "80 mg/day",
        "thiazide_diuretics": "hydrochlorothiazide",
        "calcium_channel_blocker": "amlodipine",
        "fluvastatin": "false",
        "pravastatin": "false",
        "simvastatin": "false",
        "atorvastatin": "false",
        "lovastatin": "false",
        "rosuvastatin": "true",
        "ezetimibe_mg_per_day": "10",
        "pcsk9_inhibitor": "alirocumab",
        "sodium_mmol_per_l": "138",
        "creatinine_umol_per_l": "88",
        "egfr_ml_per_min_per_1_73m2": "85",
        "cystatin_c_mg_per_l": "1",
        "gdf_15_ng_per_l": "1500",
        "total_bilirubin_mg_per_dl": "1",
        "alt_u_per_l": "25",
        "ast_u_per_l": "30",
        "troponin_t_ng_per_l": "45",
        "nt_probnp_ng_per_l": "900",
        "st2_ng_per_ml": "350",
        "hs_crp_mg_per_dl": "5",
        "total_cholesterol_mg_per_ml": "190",
        "hdl_cholesterol_mg_per_ml": "55",
        "ldl_cholesterol_mg_per_ml": "110",
        "hemoglobin_g_per_dl": "14",
    }

    complete_row: dict[str, str] = {}
    for definition in CSV_FIELD_DEFINITIONS:
        alias = definition.primary_alias
        if alias in custom_values:
            value = custom_values[alias]
        else:
            value = _sample_value_for_converter(definition.converter.__name__)
        complete_row[alias] = value
    return complete_row


def write_csv(
    tmp_path: Path,
    rows: Iterable[dict[str, str]],
    filename: str = "patients.csv",
) -> Path:
    """Write the provided rows to a CSV file and return its path."""
    fieldnames: list[str] = sorted({field for row in rows for field in row.keys()})
    path = tmp_path / filename
    with path.open("w", newline="", encoding="utf-8") as handle:
        writer = csv.DictWriter(handle, fieldnames=fieldnames)
        writer.writeheader()
        for row in rows:
            writer.writerow(row)
    return path


def test_import_patients_from_csv_basic_row(tmp_path: Path) -> None:
    """It imports a full row and normalizes the core patient parameters."""
    csv_path = write_csv(tmp_path, [make_base_row()])

    result = import_patients_from_csv(csv_path)

    assert isinstance(result, list)
    assert len(result) == 1
    patient_obj = result[0]

    assert patient_obj.name == "John Doe"

    params = patient_obj.parameters
    assert str(params.dob) == "1980-01-15"
    assert params.sex is Sex.Male
    assert params.region.value == "Western Europe"
    assert params.blood_pressure.systolic == 120
    assert params.blood_pressure.diastolic == 80
    assert params.bmi == 25
    assert params.smoking_status is SmokingStatus.Never
    assert params.statins is None
    assert params.time_since_first_event == 0
    assert params.diuretics.loop_diuretics is False


def test_import_patients_from_csv_medication_normalization(tmp_path: Path) -> None:
    """It normalizes medication-related columns into structured parameter objects."""
    row = make_base_row(
        loop_diuretics="yes",
        torasemide_mg_per_day="40",
        rosuvastatin="true",
        aspirin="aspirin 100",
        aspirin_plus_dual_antiplatelet="clopidogrel",
        aspirin_plus_low_dose_doac="apixaban",
        marcumar_falithrom="marcumar",
    )
    csv_path = write_csv(tmp_path, [row])

    result = import_patients_from_csv(csv_path)

    assert isinstance(result, list)
    params = result[0].parameters

    assert params.diuretics.loop_diuretics is True
    assert params.diuretics.torasemide.dosage is not None
    dosage = params.diuretics.torasemide.dosage
    assert dosage is not None
    assert dosage.amount == 40
    assert dosage.concentration.unit is DosageUnitName.mg
    assert dosage.concentration.time is TimeInterval.day

    assert params.statins is not None
    assert params.statins.rosuvastatin is True
    assert params.statins.atorvastatin is False

    therapy = params.antiplatelet_therapy
    assert therapy.aspirin == "aspirin 100"
    assert therapy.aspirin_plus_dual_antiplatelet == "clopidogrel"


def test_import_patients_from_csv_multiple_rows(tmp_path: Path) -> None:
    """It handles multiple patients in one file preserving order and values."""
    rows = [
        make_base_row(name="Alice Example"),
        make_base_row(
            name="Bob Example",
            systolic_blood_pressure=135,
            diastolic_blood_pressure=88,
            smoking_status="former",
        ),
    ]
    csv_path = write_csv(tmp_path, rows)

    result = import_patients_from_csv(csv_path)

    assert isinstance(result, list)
    assert [patient_obj.name for patient_obj in result] == ["Alice Example", "Bob Example"]
    assert result[1].parameters.smoking_status is SmokingStatus.Former
    assert result[1].parameters.blood_pressure.systolic == 135


def test_import_patients_from_csv_missing_required_column(tmp_path: Path) -> None:
    """It raises a descriptive error when mandatory columns are absent."""
    row = make_base_row()
    row.pop("date_of_birth")
    csv_path = write_csv(tmp_path, [row])

    with pytest.raises(ValueError) as excinfo:
        import_patients_from_csv(csv_path)

    assert "required column 'date_of_birth' is missing or empty" in str(excinfo.value)


def test_import_patients_from_csv_invalid_boolean(tmp_path: Path) -> None:
    """It raises a helpful error for boolean columns with invalid tokens."""
    csv_path = write_csv(tmp_path, [make_base_row(loop_diuretics="maybe")])

    with pytest.raises(ValueError) as excinfo:
        import_patients_from_csv(csv_path)

    assert "invalid value for 'loop_diuretics'" in str(excinfo.value)


@given(
    field_tokens=st.dictionaries(
        st.sampled_from(tuple(BOOL_OPTIONAL_FIELDS.keys())),
        st.sampled_from(BOOL_TOKENS),
        min_size=1,
        max_size=len(BOOL_OPTIONAL_FIELDS),
    )
)
@settings(max_examples=50, suppress_health_check=(HealthCheck.function_scoped_fixture,))
def test_import_patients_from_csv_optional_boolean_fields(
    tmp_path: Path, field_tokens: dict[str, tuple[str, bool | None]]
) -> None:
    """It maps optional boolean CSV values to their expected patient parameters."""
    overrides = {field: token for field, (token, _) in field_tokens.items()}
    csv_path = write_csv(tmp_path, [make_base_row(**overrides)])

    patients = import_patients_from_csv(csv_path)
    assert isinstance(patients, list)
    params = patients[0].parameters

    for csv_field, (_, expected) in field_tokens.items():
        attr_name = BOOL_OPTIONAL_FIELDS[csv_field]
        assert getattr(params, attr_name) is expected


def test_import_patients_from_csv_complete_parameter_set(tmp_path: Path) -> None:
    """It parses a fully populated CSV row into structured patient data."""
    csv_path = write_csv(tmp_path, [build_complete_row()])

    patients = import_patients_from_csv(csv_path)
    assert isinstance(patients, list)

    patient_obj = patients[0]
    params = patient_obj.parameters

    assert patient_obj.name == "Complete Patient"
    assert params.sex is Sex.Female
    assert params.smoking_status is SmokingStatus.Former
    assert params.arterial_hypertension is True
    assert params.diabetes_mellitus is False
    assert params.alcohol_consumption is None
    assert params.coronary_heart_disease is True
    assert params.myokardial_infarction is False
    assert params.time_since_first_event == 36

    heart = params.heart_insufficiency
    assert heart is not None
    assert isinstance(heart, HeartInsufficiency)
    assert heart.first_diagnosis == date(2019, 3, 14)
    assert heart.treatment_in_hospital is True
    assert heart.nyha_stage == HeartInsufficiency.NyhaStage.StageIII

    embolic = params.embolic_vascular_occlusion
    assert embolic is not None
    assert embolic.peripheral is False
    assert embolic.cerebro_vascular is True

    statins = params.statins
    assert statins is not None
    assert statins.rosuvastatin is True
    assert statins.fluvastatin is False

    diuretics = params.diuretics
    assert diuretics.loop_diuretics is True
    assert diuretics.torasemide.dosage is not None
    assert diuretics.torasemide.dosage.amount == 40
    assert diuretics.furosemide.dosage is not None
    assert diuretics.furosemide.dosage.amount == 80
    assert diuretics.thiazide_diuretics.name == "hydrochlorothiazide"

    therapy = params.antiplatelet_therapy
    assert therapy.aspirin == "aspirin"
    assert therapy.aspirin_plus_dual_antiplatelet == "clopidogrel"

    assert params.pcsk9_inhibitor.name == "alirocumab"
    assert params.ezetimibe == 10

    nested_expectations = {
        "blood_pressure.systolic": 130,
        "blood_pressure.diastolic": 82,
        "cholesterol.total": 190,
        "cholesterol.hdl": 55,
        "cholesterol.ldl": 110,
        "diuretics.torasemide.dosage.concentration.unit": DosageUnitName.mg,
        "diuretics.torasemide.dosage.concentration.time": TimeInterval.day,
        "pcsk9_inhibitor.producer": None,
    }
    for path, expected in nested_expectations.items():
        assert get_nested_attr(params, path) == expected

    assert params.sodium == 138
    assert params.creatinine == 88
    assert params.egfr == 85
    assert params.cystatin_c == 1
    assert params.gdf_15 == 1500
    assert params.total_bilirubin == 1
    assert params.nt_probnp == 900
    assert params.st2 == 350
    assert params.hs_crp == 5
    assert params.cardiac_device_implantation is True
