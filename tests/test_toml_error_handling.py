"""Tests for error handling in TOML parsing."""

import pytest

from cadicalc.patient import Parameters

# Import directly from the modules
from cadicalc.patient.medical_data import AntiplateletTherapy, Diuretics


def test_antiplatelet_therapy_from_toml_missing_field():
    """Test that an error is raised when a field is missing from AntiplateletTherapy data."""
    # Missing marcumar_falithrom field
    data = {
        "aspirin_plus_dual_antiplatelet": "",
        "aspirin_plus_low_dose_doac": "",
        "aspirin": "",
    }

    with pytest.raises(ValueError) as excinfo:
        AntiplateletTherapy.from_toml(data)

    # Verify error message contains info about missing fields
    assert "Missing required fields" in str(excinfo.value)
    assert "marcumar_falithrom" in str(excinfo.value)


def test_diuretics_from_toml_missing_field():
    """Test that an error is raised when a field is missing from Diuretics data."""
    # Missing furosemide field
    data = {
        "loop_diuretics": False,
        "torasemide": {"name": None, "dosage": None, "producer": None},
        "thiazide_diuretics": {"name": None, "dosage": None, "producer": None},
    }

    with pytest.raises(ValueError) as excinfo:
        Diuretics.from_toml(data)

    # Verify error message contains info about missing fields
    assert "Missing required fields" in str(excinfo.value)
    assert "furosemide" in str(excinfo.value)


def test_parameters_from_toml_wrong_structure():
    """Test that Parameters.from_toml raises a helpful error when field has wrong structure."""
    default_drug = {"name": None, "dosage": None, "producer": None}
    # Wrong structure for diuretics (using AntiplateletTherapy data)
    toml_data = {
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
        "cystatin_c": 0,
        "gdf_15": 0,
        "total_bilirubin": 0,
        "alt": 0,
        "ast": 0,
        "troponin_t_hs_ctnt": 0,
        "nt_probnp": 0,
        "st2": 0,
        "hs_crp": 0,
        "ezetimibe": 0,
        "blood_pressure": {"systolic": 120, "diastolic": 80},
        "antiplatelet_therapy": {
            "aspirin_plus_dual_antiplatelet": "",
            "aspirin_plus_low_dose_doac": "",
            "aspirin": "",
            "marcumar_falithrom": "",
        },
        "cholesterol": {"total": 100, "hdl": 50, "ldl": 50},
        "ace_inhibitor": default_drug,
        "angiotensin_receptor_blocker": default_drug,
        "mineralocorticoid_receptor_antagonist": default_drug,
        "sacubitril_valsartan": default_drug,
        "sglt_inhibitor": default_drug,
        "beta_blocker": default_drug,
        "calcium_channel_blocker": default_drug,
        "pcsk9_inhibitor": default_drug,
        # Optional fields
        "ethnicity": None,
        "arterial_hypertension": None,
        "diabetis_mellitus": None,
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
        # Wrong structure - using AntiplateletTherapy data for diuretics
        "diuretics": {
            "aspirin_plus_dual_antiplatelet": "",
            "aspirin_plus_low_dose_doac": "",
            "aspirin": "",
            "marcumar_falithrom": "",
        },
    }

    with pytest.raises(ValueError) as excinfo:
        Parameters.from_toml(toml_data)

    # Verify error message is helpful
    err_msg = str(excinfo.value)
    assert "diuretics" in err_msg
    assert "missing required subfields" in err_msg
    assert "loop_diuretics" in err_msg


def test_parameters_from_toml_correct_structure():
    """Test that Parameters.from_toml works with correct data structures."""
    default_drug = {"name": None, "dosage": None, "producer": None}
    # Correct structures for both diuretics and antiplatelet_therapy
    toml_data = {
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
        "cystatin_c": 0,
        "gdf_15": 0,
        "total_bilirubin": 0,
        "alt": 0,
        "ast": 0,
        "troponin_t_hs_ctnt": 0,
        "nt_probnp": 0,
        "st2": 0,
        "hs_crp": 0,
        "ezetimibe": 0,
        "blood_pressure": {"systolic": 120, "diastolic": 80},
        "antiplatelet_therapy": {
            "aspirin_plus_dual_antiplatelet": "",
            "aspirin_plus_low_dose_doac": "",
            "aspirin": "",
            "marcumar_falithrom": "",
        },
        "cholesterol": {"total": 100, "hdl": 50, "ldl": 50},
        "ace_inhibitor": default_drug,
        "angiotensin_receptor_blocker": default_drug,
        "mineralocorticoid_receptor_antagonist": default_drug,
        "sacubitril_valsartan": default_drug,
        "sglt_inhibitor": default_drug,
        "beta_blocker": default_drug,
        "calcium_channel_blocker": default_drug,
        "pcsk9_inhibitor": default_drug,
        # Optional fields
        "ethnicity": None,
        "arterial_hypertension": None,
        "diabetis_mellitus": None,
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
        # Correct structure for diuretics
        "diuretics": {
            "loop_diuretics": False,
            "torasemide": default_drug,
            "furosemide": default_drug,
            "thiazide_diuretics": default_drug,
        },
    }

    # This should not raise an exception
    try:
        Parameters.from_toml(toml_data)
    except ValueError as e:
        pytest.fail(f"Parameters.from_toml raised ValueError unexpectedly: {e}")
