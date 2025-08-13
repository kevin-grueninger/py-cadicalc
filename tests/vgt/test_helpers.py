"""Test helper functions for VGT tests.

This module contains helper functions specifically for testing that should not be
mixed with production code.
"""

from unittest.mock import MagicMock


def mock_get_chads_vasc_params(mock_patient: MagicMock) -> dict:
    """Extract CHA₂DS₂-VASc parameters from a mock patient object for testing.
    
    Args:
        mock_patient: Mock patient object with test attributes
        
    Returns:
        A dictionary of parameters suitable for CHA₂DS₂-VASc score calculation.
    """
    return {
        "congestive_heart_failure": int(getattr(mock_patient, 'has_heart_failure', False)),
        "arterial_hypertension": int(getattr(mock_patient, 'has_hypertension', False)),
        "age": getattr(mock_patient, 'age_years', 0),
        "diabetes_mellitus": int(getattr(mock_patient, 'has_diabetes', False)),
        "stroke": int(getattr(mock_patient, 'has_stroke_tia', False)),
        "vascular_disease": int(getattr(mock_patient, 'has_vascular_disease', False)),
        "sex": int(getattr(mock_patient, 'sex', 'Male') == 'Female'),  # 1 for female, 0 for male
    }


def mock_get_smart_params(mock_patient: MagicMock) -> dict:
    """Extract SMART score parameters from a mock patient object for testing.
    
    Args:
        mock_patient: Mock patient object with test attributes
        
    Returns:
        A dictionary of parameters suitable for SMART score calculation.
    """
    return {
        "age": getattr(mock_patient, 'age_years', 0),
        "male": int(getattr(mock_patient, 'sex', 'Male') == 'Male'),
        "smoking": int(getattr(mock_patient, 'has_smoking', False)),
        "systolic_bp": getattr(mock_patient, 'systolic_bp', 120),
        "diabetes_mellitus": int(getattr(mock_patient, 'has_diabetes', False)),
        "coronary_heart_disease": int(getattr(mock_patient, 'has_coronary_disease', False)),
        "cerebrovascular_disease": int(getattr(mock_patient, 'has_stroke', False)),
        "peripheral_arterial_disease": int(getattr(mock_patient, 'has_peripheral_disease', False)),
        "abdominal_aortic_aneurysm": int(getattr(mock_patient, 'has_aneurysm', False)),
        "hf_duration": getattr(mock_patient, 'heart_failure_duration', 0),
        "hdl_cholesterol": getattr(mock_patient, 'hdl_cholesterol', 60),
        "total_cholesterol": getattr(mock_patient, 'total_cholesterol', 200),
        "egfr": getattr(mock_patient, 'egfr', 90),
        "hs_crp": getattr(mock_patient, 'hs_crp', 2.0),
        "antithrombotic": int(getattr(mock_patient, 'on_antithrombotic', False)),
    }


def mock_get_has_bled_params(mock_patient: MagicMock) -> dict:
    """Extract HAS-BLED parameters from a mock patient object for testing.
    
    Args:
        mock_patient: Mock patient object with test attributes
        
    Returns:
        A dictionary of parameters suitable for HAS-BLED score calculation.
    """
    age = getattr(mock_patient, 'age_years', 0)
    return {
        "age": age,
        "arterial_hypertension": int(getattr(mock_patient, 'has_hypertension', False)),
        "abnormal_renal_function": int(getattr(mock_patient, 'has_kidney_disease', False)),
        "abnormal_liver_function": int(getattr(mock_patient, 'has_liver_disease', False)),
        "stroke": int(getattr(mock_patient, 'has_stroke_tia', False)),
        "previous_bleeding": int(getattr(mock_patient, 'has_bleeding_history', False)),
        "labile_inr": 0,  # Default to 0 as this is hard to determine from available data
        "elderly": int(age > 65),
        "drugs_alcohol": int(getattr(mock_patient, 'has_alcohol_drugs', False)),
        "systolic_blood_pressure": getattr(mock_patient, 'systolic_bp', 120),
    }


def create_mock_patient(**kwargs) -> MagicMock:  # type: ignore
    """Create a mock patient with the specified attributes for testing.
    
    Args:
        **kwargs: Patient attributes to set on the mock
        
    Returns:
        A MagicMock configured with the specified patient attributes
    """
    mock_patient = MagicMock()
    for key, value in kwargs.items():
        setattr(mock_patient, key, value)
    return mock_patient
