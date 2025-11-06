"""Tests for error handling in TOML parsing."""

import pytest

from cadicalc.patient import Parameters
from cadicalc.patient.medical_data import AntiplateletTherapy, Diuretics


def test_antiplatelet_therapy_from_toml_missing_field() -> None:
    """Test that AntiplateletTherapy.from_toml raises a helpful error when a field is missing."""
    # Missing 'aspirin' field
    toml_data = {
        "aspirin_plus_dual_antiplatelet": "clopidogrel",
        "aspirin_plus_low_dose_doac": "",
        "marcumar_falithrom": "",
    }
    with pytest.raises(ValueError) as excinfo:
        AntiplateletTherapy.from_toml(toml_data)
    # Verify error message is helpful
    err_msg = str(excinfo.value)
    assert "aspirin" in err_msg
    assert "Missing required fields" in err_msg  # Updated assertion


def test_diuretics_from_toml_missing_field() -> None:
    """Test that Diuretics.from_toml raises a helpful error when a field is missing."""
    # Missing 'loop_diuretics' field
    toml_data = {
        "torasemide": {"name": "Torasemid", "dosage": "10mg", "producer": None},
        "furosemide": {"name": None, "dosage": None, "producer": None},
        "thiazide_diuretics": {"name": None, "dosage": None, "producer": None},
    }
    with pytest.raises(ValueError) as excinfo:
        Diuretics.from_toml(toml_data)
    # Verify error message is helpful
    err_msg = str(excinfo.value)
    assert "loop_diuretics" in err_msg
    assert "Missing required fields" in err_msg  # Updated assertion

    # Test for detecting AntiplateletTherapy data
    toml_data_wrong_type = {
        "aspirin_plus_dual_antiplatelet": "clopidogrel",
        "aspirin_plus_low_dose_doac": "rivaroxaban",
        "aspirin": "100mg",
        "marcumar_falithrom": "falithrom",
    }
    with pytest.raises(ValueError) as excinfo_wrong_type:
        Diuretics.from_toml(toml_data_wrong_type)
    err_msg_wrong_type = str(excinfo_wrong_type.value)
    assert (
        "This appears to be AntiplateletTherapy data rather than Diuretics data."
        in err_msg_wrong_type
    )


# Helper to create a base valid TOML data for Parameters
def get_base_parameters_toml_data() -> dict:
    """Provides a base TOML data dictionary with all non-optional Parameters fields."""
    return {
        "dob": "1990-01-01",
        "sex": "Male",
        "region": "Europe",
        "height": 180,
        "weight": 75,
        "bmi": 23,
        "smoking_status": "Never",
        "time_since_first_event": 0,
        "lvef": 55,
        "sodium": 140,
        "creatinine": 80,
        "egfr": 90,
        "hemoglobin": 15,
        "blood_pressure": {"systolic": 120, "diastolic": 80},
        "antiplatelet_therapy": {
            "aspirin_plus_dual_antiplatelet": "",
            "aspirin_plus_low_dose_doac": "",
            "aspirin": "",
            "marcumar_falithrom": "",
        },
        "cholesterol": {"total": 200, "hdl": 50, "ldl": 130},
        "ace_inhibitor": {"name": "Lisinopril", "dosage": "10mg", "producer": "Generic"},
        "angiotensin_receptor_blocker": {"name": None, "dosage": None, "producer": None},
        "mineralocorticoid_receptor_antagonist": {"name": None, "dosage": None, "producer": None},
        "sacubitril_valsartan": {"name": None, "dosage": None, "producer": None},
        "sglt_inhibitor": {"name": None, "dosage": None, "producer": None},
        "beta_blocker": {"name": "Metoprolol", "dosage": "50mg", "producer": "Generic"},
        "calcium_channel_blocker": {"name": None, "dosage": None, "producer": None},
        "pcsk9_inhibitor": {"name": None, "dosage": None, "producer": None},
        "ezetimibe": 10,
        "cystatin_c": 1,
        "gdf_15": 1000,
        "total_bilirubin": 1,
        "alt": 30,
        "ast": 30,
        "troponin_t_hs_ctnt": 5,
        "nt_probnp": 100,
        "st2": 30,
        "hs_crp": 2,
        # Optional fields are set to None or can be omitted if parser handles missing keys as None
        "ethnicity": None,
        "arterial_hypertension": None,
        "diabetes_mellitus": None,
        "alcohol_consumption": None,
        "coronary_heart_disease": None,
        "myokardial_infarction": None,
        "heart_insufficiency": None,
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
        "statins": None,
    }


def test_parameters_from_toml_wrong_structure() -> None:
    """Test Parameters.from_toml raises helpful error for wrong field structure."""
    toml_data = get_base_parameters_toml_data()
    # Intentionally use wrong structure for diuretics
    toml_data["diuretics"] = {
        "aspirin_plus_dual_antiplatelet": "",  # This is AntiplateletTherapy structure
        "aspirin_plus_low_dose_doac": "",
        "aspirin": "",
        "marcumar_falithrom": "",
    }

    with pytest.raises(ValueError) as excinfo:
        Parameters.from_toml(toml_data)

    err_msg = str(excinfo.value)
    assert "diuretics" in err_msg
    # Check for specific error messages
    assert (
        "missing required subfields" in err_msg
        or "Data appears to be for AntiplateletTherapy" in err_msg
        or "Field 'diuretics' is missing required subfields" in err_msg
    )


def test_parameters_from_toml_correct_structure() -> None:
    """Test Parameters.from_toml works with correct data structures."""
    toml_data = get_base_parameters_toml_data()
    # Ensure correct structure for diuretics
    toml_data["diuretics"] = {
        "loop_diuretics": False,
        "torasemide": {"name": None, "dosage": None, "producer": None},
        "furosemide": {"name": None, "dosage": None, "producer": None},
        "thiazide_diuretics": {"name": None, "dosage": None, "producer": None},
    }

    try:
        Parameters.from_toml(toml_data)
    except ValueError as e:
        pytest.fail(f"Parameters.from_toml raised ValueError unexpectedly: {e}")
