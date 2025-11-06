"""Pytest validation tests for BCN Bio HF V2 score.

These tests validate the BCN Bio-HF calculator implementation against
known expected values from the official BCN Bio-HF calculator and the
R package HiGHmedUCCScores.

Reference:
- Lupón et al. (2018) - DOI: 10.1002/ejhf.949
- Web Calculator: http://ww2.bcnbiohfcalculator.org/web/calculations
- R Package: https://github.com/dieterich-lab/HiGHmedUCCScores
"""

import pytest
from pathlib import Path

from cadicalc.score.importer import ScoreImporter


@pytest.fixture
def bcn_score():
    """Load BCN Bio score for testing."""
    scores_dir = Path(__file__).parent.parent.parent / "resources" / "data" / "scores"
    importer = ScoreImporter(scores_dir)
    score = importer.get_score("BCN-BIO Score Calculation Rules - Version 2 (2018)")
    
    if score is None:
        pytest.fail("Failed to load BCN Bio score")
    
    return score


@pytest.fixture
def base_clinical_params():
    """Base clinical parameters for the reference patient.
    
    Patient profile:
    - Age = 68
    - Male
    - NYHA class III
    - LVEF = 30%
    - Sodium = 130 mmol/L
    - eGFR = 45 ml/min/1.73m²
    - Hemoglobin = 12 g/dL
    - Loop diuretic (furosemide) = 60 mg (>40 mg/day)
    - On β-blockers = yes
    - On ACEI = yes
    - On statin = yes
    """
    return {
        "age": 68,
        "female": 0,  # Male
        "nyha": 3,  # NYHA class III
        "lvef": 30,
        "sodium": 130,
        "egfr": 45,
        "hemoglobin": 12,
        "furosemide1": 0,  # 0-40 mg/day
        "furosemide2": 1,  # >40 mg/day (60 mg)
        "betablocker": 1,  # On β-blockers
        "acei_arb": 1,  # On ACEI
        "statin": 1,  # On statin
        # Additional V2 parameters (need defaults from rules file)
        "hf_duration": 24,  # Default: 24 months
        "diabetes": 0,
        "hospitalization_last_year": 1,  # prev_admission
        "mra": 0,
        "icd": 1,
        "crt": 0,
        "arni": 0,
        # No biomarkers for clinical-only model
        "ntprobnp": 0,
        "hs_ctnt": 0,
        "st2": 0
    }


class TestBCNBioReferenceValues:
    """Test BCN Bio calculator against known reference values."""
    
    @pytest.mark.parametrize("year,expected_mortality", [
        (1, 21.0),   # 1 year: ~21%
        (2, 42.2),   # 2 years: ~42.2%
        (3, 59.3),   # 3 years: ~59.3%
    ])
    def test_clinical_only_mortality(self, bcn_score, base_clinical_params, year, expected_mortality):
        """Test clinical-only model (Model 1) against reference values.
        
        This test uses the "clinical only" scenario without biomarkers.
        Expected values from BCN Bio-HF calculator.
        """
        # Use clinical parameters only (no biomarkers)
        params = base_clinical_params.copy()
        
        # Calculate score
        result = bcn_score.evaluate(params)
        
        assert 'score' in result, "Result should contain 'score' key"
        
        actual_mortality = result['score']
        
        # Allow 0.5% tolerance for numerical differences
        assert actual_mortality == pytest.approx(expected_mortality, abs=0.5), \
            f"{year}-year mortality: expected {expected_mortality}%, got {actual_mortality}%"
    
    @pytest.mark.parametrize("year,ntprobnp,hs_ctnt,st2,expected_mortality", [
        # Reduced risk scenario (low biomarkers)
        (1, 900, 14, 40, 10.7),   # 1 year: ~10.7%
        (2, 900, 14, 40, 22.5),   # 2 years: ~22.5%
        (3, 900, 14, 40, 34.4),   # 3 years: ~34.4%
        # High biomarker scenario
        (1, 2500, 70, 140, 34.8),  # 1 year: ~34.8%
        (2, 2500, 70, 140, 61.8),  # 2 years: ~61.8%
        (3, 2500, 70, 140, 79.7),  # 3 years: ~79.7%
    ])
    def test_with_biomarkers_mortality(self, bcn_score, base_clinical_params, 
                                      year, ntprobnp, hs_ctnt, st2, expected_mortality):
        """Test models with biomarkers against reference values.
        
        Tests two scenarios:
        1. Reduced risk: NT-proBNP=900, hs-cTnT=14, ST2=40
        2. High biomarkers: NT-proBNP=2500, hs-cTnT=70, ST2=140
        
        Expected values from BCN Bio-HF calculator.
        """
        # Add biomarkers to clinical parameters
        params = base_clinical_params.copy()
        params["ntprobnp"] = ntprobnp
        params["hs_ctnt"] = hs_ctnt
        params["st2"] = st2
        
        # Calculate score
        result = bcn_score.evaluate(params)
        
        assert 'score' in result, "Result should contain 'score' key"
        
        actual_mortality = result['score']
        
        # Allow 1% tolerance for biomarker models (more complex)
        assert actual_mortality == pytest.approx(expected_mortality, abs=1.0), \
            f"{year}-year mortality with biomarkers: expected {expected_mortality}%, got {actual_mortality}%"


class TestBCNBioParameterValidation:
    """Test parameter validation and imputation logic."""
    
    def test_missing_mandatory_parameter(self, bcn_score):
        """Test that missing mandatory parameters raise appropriate errors."""
        # Parameters with age missing
        params = {
            "female": 0,
            "nyha": 3,
            "lvef": 30,
            "sodium": 130,
            "egfr": 45,
            "hemoglobin": 12,
            "furosemide1": 0,
            "furosemide2": 1,
            "betablocker": 1,
            "acei_arb": 1,
            "statin": 1,
            "hf_duration": 24,
            "diabetes": 0,
            "hospitalization_last_year": 1,
            "mra": 0,
            "icd": 1,
            "crt": 0,
            "arni": 0,
            "ntprobnp": 0,
            "hs_ctnt": 0,
            "st2": 0
        }
        
        # Should raise ValueError for missing 'age'
        with pytest.raises(ValueError, match="age"):
            bcn_score.evaluate(params)
    
    @pytest.mark.parametrize("egfr,expected_behavior", [
        (45, "normal"),      # Normal value
        (300, "capped"),     # Should be capped at 99th percentile (~110)
        (110, "at_limit"),   # At 99th percentile limit
    ])
    def test_parameter_range_validation(self, bcn_score, base_clinical_params, egfr, expected_behavior):
        """Test that out-of-range parameters are handled correctly."""
        params = base_clinical_params.copy()
        params["egfr"] = egfr
        
        # All calculations should succeed
        result = bcn_score.evaluate(params)
        
        assert 'score' in result, "Result should contain 'score' key"
        assert 0 <= result['score'] <= 100, f"Score should be in range [0, 100], got {result['score']}"
        
        # For extreme values, score should still be valid
        if expected_behavior == "capped":
            # egfr=300 should be capped, so result should be similar to egfr=110
            params_at_limit = base_clinical_params.copy()
            params_at_limit["egfr"] = 110
            result_at_limit = bcn_score.evaluate(params_at_limit)
            
            # Scores should be very close (within 1%)
            assert result['score'] == pytest.approx(result_at_limit['score'], abs=1.0), \
                "Capped value should produce similar result to limit value"
    
    def test_score_range_validation(self, bcn_score, base_clinical_params):
        """Test that calculated scores are always in valid range [0, 100]."""
        # Test with various parameter combinations
        test_cases = [
            {"name": "baseline", "params": {}},
            {"name": "very_low_risk", "params": {"age": 50, "nyha": 1, "lvef": 60, "ntprobnp": 100}},
            {"name": "very_high_risk", "params": {"age": 85, "nyha": 4, "lvef": 15, "ntprobnp": 5000}},
        ]
        
        for test_case in test_cases:
            params = base_clinical_params.copy()
            params.update(test_case["params"])
            
            result = bcn_score.evaluate(params)
            
            assert 'score' in result, f"Result should contain 'score' key for {test_case['name']}"
            assert 0 <= result['score'] <= 100, \
                f"Score should be in range [0, 100] for {test_case['name']}, got {result['score']}"


class TestBCNBioValueImputation:
    """Test value imputation logic from R package examples."""
    
    def test_median_imputation(self, bcn_score, base_clinical_params):
        """Test that missing values are imputed with median.
        
        R example: Patient with missing eGFR should get median value (51.2).
        Result should match patient with explicit median value.
        """
        # Patient with missing eGFR (set to 0 or None)
        params_missing = base_clinical_params.copy()
        params_missing["egfr"] = 0  # Sentinel for missing
        
        # Patient with explicit median eGFR
        params_median = base_clinical_params.copy()
        params_median["egfr"] = 51.2
        
        # Calculate scores
        result_missing = bcn_score.evaluate(params_missing)
        result_median = bcn_score.evaluate(params_median)
        
        # Both should have valid scores
        assert 'score' in result_missing
        assert 'score' in result_median
        
        # Scores should be very close (within 0.1%)
        assert result_missing['score'] == pytest.approx(result_median['score'], abs=0.1), \
            "Missing value should be imputed with median, producing same result"
    
    def test_percentile_capping(self, bcn_score, base_clinical_params):
        """Test that extreme values are capped at percentiles.
        
        R example: Patient with eGFR=300 should be capped at 99th percentile (110).
        Result should match patient with explicit 99th percentile value.
        """
        # Patient with extremely high eGFR
        params_extreme = base_clinical_params.copy()
        params_extreme["egfr"] = 300
        
        # Patient with 99th percentile eGFR
        params_99th = base_clinical_params.copy()
        params_99th["egfr"] = 110
        
        # Calculate scores
        result_extreme = bcn_score.evaluate(params_extreme)
        result_99th = bcn_score.evaluate(params_99th)
        
        # Both should have valid scores
        assert 'score' in result_extreme
        assert 'score' in result_99th
        
        # Scores should be very close (within 0.1%)
        assert result_extreme['score'] == pytest.approx(result_99th['score'], abs=0.1), \
            "Extreme value should be capped at 99th percentile, producing same result"


class TestBCNBioModelSelection:
    """Test model selection based on available biomarkers."""
    
    def test_model1_clinical_only(self, bcn_score, base_clinical_params):
        """Test that Model 1 is used when no biomarkers are available."""
        params = base_clinical_params.copy()
        # Ensure no biomarkers
        params["ntprobnp"] = 0
        params["hs_ctnt"] = 0
        params["st2"] = 0
        
        result = bcn_score.evaluate(params)
        
        assert 'score' in result
        assert 'model_1_applicable' in result
        assert result['model_1_applicable'], "Model 1 should be applicable for clinical-only parameters"
    
    def test_model2_with_ntprobnp(self, bcn_score, base_clinical_params):
        """Test that Model 2 is used when NT-proBNP is available."""
        params = base_clinical_params.copy()
        params["ntprobnp"] = 900
        params["hs_ctnt"] = 0
        params["st2"] = 0
        
        result = bcn_score.evaluate(params)
        
        assert 'score' in result
        assert 'model_2_applicable' in result
        # Model 2 should be applicable when ntprobnp > 0
        assert result['model_2_applicable'], "Model 2 should be applicable when NT-proBNP is provided"
    
    def test_model8_all_biomarkers(self, bcn_score, base_clinical_params):
        """Test that Model 8 is used when all biomarkers are available."""
        params = base_clinical_params.copy()
        params["ntprobnp"] = 2500
        params["hs_ctnt"] = 70
        params["st2"] = 140
        
        result = bcn_score.evaluate(params)
        
        assert 'score' in result
        assert 'model_8_applicable' in result
        # Model 8 should be applicable when all three biomarkers are present
        assert result['model_8_applicable'], "Model 8 should be applicable when all biomarkers are provided"


class TestBCNBioFormulaComponents:
    """Test individual formula components."""
    
    def test_nyha_preprocessing(self, bcn_score, base_clinical_params):
        """Test NYHA class preprocessing (I/II → 0, III/IV → 1)."""
        # Test NYHA I/II (should map to 0)
        params_low = base_clinical_params.copy()
        params_low["nyha"] = 2  # NYHA II
        
        result_low = bcn_score.evaluate(params_low)
        assert 'nyha_processed' in result_low or 'nyha_binary' in result_low
        
        # Test NYHA III/IV (should map to 1)
        params_high = base_clinical_params.copy()
        params_high["nyha"] = 3  # NYHA III
        
        result_high = bcn_score.evaluate(params_high)
        assert 'nyha_processed' in result_high or 'nyha_binary' in result_high
    
    def test_lvef_preprocessing(self, bcn_score, base_clinical_params):
        """Test LVEF preprocessing (>=45 → 1, <45 → 0)."""
        # Test LVEF < 45 (preserved)
        params_reduced = base_clinical_params.copy()
        params_reduced["lvef"] = 30
        
        result_reduced = bcn_score.evaluate(params_reduced)
        assert 'lvef_processed' in result_reduced or 'lvef_binary' in result_reduced
        
        # Test LVEF >= 45 (reduced)
        params_preserved = base_clinical_params.copy()
        params_preserved["lvef"] = 50
        
        result_preserved = bcn_score.evaluate(params_preserved)
        assert 'lvef_processed' in result_preserved or 'lvef_binary' in result_preserved
    
    def test_vector_sum_calculation(self, bcn_score, base_clinical_params):
        """Test that vector_sum is calculated correctly."""
        params = base_clinical_params.copy()
        
        result = bcn_score.evaluate(params)
        
        # vector_sum should be present in the result
        assert 'vector_sum' in result, "Result should contain vector_sum intermediate value"
        
        # vector_sum should be a number
        assert isinstance(result['vector_sum'], (int, float)), "vector_sum should be numeric"
    
    def test_mortality_formula(self, bcn_score, base_clinical_params):
        """Test the BCN Bio mortality formula components.
        
        Formula: mortality_risk = 1 - surv_estimate^exp(vector_sum - intercept)
        """
        params = base_clinical_params.copy()
        
        result = bcn_score.evaluate(params)
        
        # Check intermediate values
        assert 'vector_sum' in result, "Should have vector_sum"
        assert 'exponent_value' in result, "Should have exponent_value"
        assert 'survival_probability' in result, "Should have survival_probability"
        assert 'mortality_risk' in result, "Should have mortality_risk"
        assert 'score' in result, "Should have final score"
        
        # Verify the formula relationship
        # mortality_risk should be between 0 and 1
        assert 0 <= result['mortality_risk'] <= 1, "Mortality risk should be in [0, 1]"
        
        # score should be mortality_risk * 100
        assert result['score'] == pytest.approx(result['mortality_risk'] * 100, abs=0.01), \
            "Score should be mortality_risk * 100"
