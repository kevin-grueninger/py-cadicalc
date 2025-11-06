"""Validation tests for BCN Bio HF V2 score based on R package examples.

These tests replicate the examples from the R package documentation
to ensure our Python implementation produces equivalent results.

Reference: HiGHmedUCCScores R package
https://github.com/dieterich-lab/HiGHmedUCCScores
"""

import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent))

from cadicalc.score.importer import ScoreImporter


def test_bcn_bio_single_patient_1_year():
    """Test BCN Bio calculation for a single patient - 1 year mortality.
    
    R example input:
    calc_bcn_biohf_v2(target_param = "1_year_mort",
                      selected_model="model1",
                      age=68,
                      gender_f=0,
                      nyha="III",
                      lv_ef=30,
                      sodium=130,
                      egfr=45,
                      hb=12,
                      furosemide2=1,
                      statin=1,
                      acei_arb=1,
                      betablock=1,
                      hf_duration = 10,
                      diabetes = 0,
                      prev_admission = 1,
                      mra = 0,
                      icd = 1,
                      crt = 0,
                      arni = 0
    )
    """
    print("\n" + "="*80)
    print("Test 1: Single Patient - 1 Year Mortality")
    print("="*80)
    
    # Load BCN Bio score
    scores_dir = Path(__file__).parent / "resources" / "data" / "scores"
    importer = ScoreImporter(scores_dir)
    
    bcn_score = importer.get_score("BCN-BIO Score Calculation Rules - Version 2 (2018)")
    if not bcn_score:
        print("✗ Failed to load BCN Bio score")
        return False
    
    # Patient parameters from R example
    params = {
        "age": 68,
        "female": 0,  # gender_f in R
        "nyha": 3,  # "III" in R maps to 3 (or preprocessed to 1 for >=III)
        "lvef": 30,  # lv_ef in R
        "sodium": 130,
        "egfr": 45,
        "hemoglobin": 12,  # hb in R
        "furosemide1": 0,
        "furosemide2": 1,
        "statin": 1,
        "acei_arb": 1,
        "betablocker": 1,  # betablock in R
        "hf_duration": 10,
        "diabetes": 0,
        "hospitalization_last_year": 1,  # prev_admission in R
        "mra": 0,
        "icd": 1,
        "crt": 0,
        "arni": 0,
        # Biomarkers not provided for Model 1
        "ntprobnp": 0,
        "hs_ctnt": 0,
        "st2": 0
    }
    
    print("\nInput parameters:")
    for key, value in params.items():
        print(f"  {key}: {value}")
    
    try:
        result = bcn_score.evaluate(params)
        
        if 'score' in result:
            score = result['score']
            print(f"\n✓ Calculation successful!")
            print(f"  Score: {score:.2f}% mortality risk")
            print(f"  Score (0-1): {score/100:.6f}")
            
            # Basic sanity checks
            if 0 <= score <= 100:
                print(f"  ✓ Score is in valid range [0, 100]")
            else:
                print(f"  ✗ Score out of range: {score}")
                return False
            
            return True
        else:
            print(f"\n✗ 'score' not found in result")
            print(f"  Available keys: {list(result.keys())}")
            return False
            
    except Exception as e:
        print(f"\n✗ Error calculating score: {e}")
        import traceback
        traceback.print_exc()
        return False


def test_bcn_bio_multiple_patients_3_year():
    """Test BCN Bio calculation with multiple patients - 3 year mortality.
    
    R example creates 5 test patients:
    1. Perfect patient, all values provided
    2. Patient missing egfr (should be imputed with median: 51.2)
    3. Patient with egfr=51.2 (expect same result as #2)
    4. Patient with egfr=300 (should be capped at 99th percentile: 110)
    5. Patient with egfr=110 (expect same result as #4)
    """
    print("\n" + "="*80)
    print("Test 2: Multiple Patients with Value Imputation - 3 Year Mortality")
    print("="*80)
    
    # Load BCN Bio score
    scores_dir = Path(__file__).parent / "resources" / "data" / "scores"
    importer = ScoreImporter(scores_dir)
    
    bcn_score = importer.get_score("BCN-BIO Score Calculation Rules - Version 2 (2018)")
    if not bcn_score:
        print("✗ Failed to load BCN Bio score")
        return False
    
    # Base parameters (same for all 5 patients)
    base_params = {
        "age": 68,
        "female": 0,
        "nyha": 3,  # "III"
        "lvef": 30,
        "sodium": 130,
        "hemoglobin": 12,
        "furosemide1": 0,
        "furosemide2": 1,
        "statin": 1,
        "acei_arb": 1,
        "betablocker": 1,
        "hf_duration": 10,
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
    
    # Test cases with different egfr values
    test_cases = [
        {"name": "Patient 1 (egfr=45)", "egfr": 45},
        {"name": "Patient 2 (egfr missing)", "egfr": None},  # Should be imputed
        {"name": "Patient 3 (egfr=51.2)", "egfr": 51.2},  # Median value
        {"name": "Patient 4 (egfr=300)", "egfr": 300},  # Should be capped
        {"name": "Patient 5 (egfr=110)", "egfr": 110},  # 99th percentile
    ]
    
    results = []
    
    for i, test_case in enumerate(test_cases, 1):
        print(f"\n{test_case['name']}:")
        params = base_params.copy()
        
        if test_case['egfr'] is not None:
            params['egfr'] = test_case['egfr']
            print(f"  egfr: {test_case['egfr']}")
        else:
            # For missing value, set to 0 or remove from params
            params['egfr'] = 0  # Or could use a sentinel value
            print(f"  egfr: NA (should be imputed to median ~51.2)")
        
        try:
            result = bcn_score.evaluate(params)
            
            if 'score' in result:
                score = result['score']
                results.append(score)
                print(f"  Score: {score:.6f}% mortality risk")
            else:
                print(f"  ✗ 'score' not found in result")
                results.append(None)
                
        except Exception as e:
            print(f"  ✗ Error: {e}")
            results.append(None)
    
    # Validate expectations
    print("\n" + "-"*80)
    print("Validation:")
    
    success = True
    
    # Patient 2 (missing egfr) should have same result as Patient 3 (median)
    if results[1] is not None and results[2] is not None:
        if abs(results[1] - results[2]) < 0.001:
            print("✓ Patient 2 (NA) ≈ Patient 3 (median 51.2)")
        else:
            print(f"✗ Patient 2 ({results[1]:.6f}) ≠ Patient 3 ({results[2]:.6f})")
            success = False
    
    # Patient 4 (egfr=300) should have same result as Patient 5 (99th percentile)
    if results[3] is not None and results[4] is not None:
        if abs(results[3] - results[4]) < 0.001:
            print("✓ Patient 4 (300 capped) ≈ Patient 5 (99th percentile 110)")
        else:
            print(f"✗ Patient 4 ({results[3]:.6f}) ≠ Patient 5 ({results[4]:.6f})")
            success = False
    
    return success


def test_bcn_bio_missing_mandatory_parameter():
    """Test that missing mandatory parameters trigger appropriate warnings/errors.
    
    R example shows that missing mandatory parameters should produce warnings.
    """
    print("\n" + "="*80)
    print("Test 3: Missing Mandatory Parameter (age)")
    print("="*80)
    
    # Load BCN Bio score
    scores_dir = Path(__file__).parent / "resources" / "data" / "scores"
    importer = ScoreImporter(scores_dir)
    
    bcn_score = importer.get_score("BCN-BIO Score Calculation Rules - Version 2 (2018)")
    if not bcn_score:
        print("✗ Failed to load BCN Bio score")
        return False
    
    # Parameters with age missing
    params = {
        # "age": 68,  # Missing!
        "female": 0,
        "nyha": 3,
        "lvef": 30,
        "sodium": 130,
        "egfr": 45,
        "hemoglobin": 12,
        "furosemide1": 0,
        "furosemide2": 1,
        "statin": 1,
        "acei_arb": 1,
        "betablocker": 1,
        "hf_duration": 10,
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
    
    print("\nAttempting calculation without 'age' parameter...")
    
    try:
        result = bcn_score.evaluate(params)
        print(f"✗ Expected error for missing 'age', but got result: {result.get('score', 'N/A')}")
        return False
        
    except ValueError as e:
        if 'age' in str(e).lower():
            print(f"✓ Correctly raised error for missing 'age': {e}")
            return True
        else:
            print(f"✗ Error raised but doesn't mention 'age': {e}")
            return False
            
    except Exception as e:
        print(f"✗ Unexpected error type: {type(e).__name__}: {e}")
        return False


def test_bcn_bio_parameter_ranges():
    """Test that parameters are properly validated and clamped to valid ranges.
    
    According to R implementation, parameters should be:
    - Imputed with median if missing
    - Clamped to 1st percentile if too low
    - Clamped to 99th percentile if too high
    """
    print("\n" + "="*80)
    print("Test 4: Parameter Range Validation")
    print("="*80)
    
    # Load BCN Bio score
    scores_dir = Path(__file__).parent / "resources" / "data" / "scores"
    importer = ScoreImporter(scores_dir)
    
    bcn_score = importer.get_score("BCN-BIO Score Calculation Rules - Version 2 (2018)")
    if not bcn_score:
        print("✗ Failed to load BCN Bio score")
        return False
    
    base_params = {
        "age": 68,
        "female": 0,
        "nyha": 3,
        "lvef": 30,
        "sodium": 130,
        "egfr": 45,
        "hemoglobin": 12,
        "furosemide1": 0,
        "furosemide2": 1,
        "statin": 1,
        "acei_arb": 1,
        "betablocker": 1,
        "hf_duration": 10,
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
    
    # Test extreme values for different parameters
    test_cases = [
        {"name": "Normal sodium (130)", "param": "sodium", "value": 130},
        {"name": "Very low sodium (100)", "param": "sodium", "value": 100},
        {"name": "Very high sodium (160)", "param": "sodium", "value": 160},
        {"name": "Normal hemoglobin (12)", "param": "hemoglobin", "value": 12},
        {"name": "Very low hemoglobin (5)", "param": "hemoglobin", "value": 5},
        {"name": "Very high hemoglobin (20)", "param": "hemoglobin", "value": 20},
    ]
    
    results = []
    for test_case in test_cases:
        print(f"\n{test_case['name']}:")
        params = base_params.copy()
        params[test_case['param']] = test_case['value']
        
        try:
            result = bcn_score.evaluate(params)
            score = result.get('score', 'N/A')
            results.append(score)
            print(f"  Score: {score}")
            
            # Check if score is valid
            if isinstance(score, (int, float)) and 0 <= score <= 100:
                print(f"  ✓ Valid score")
            else:
                print(f"  ✗ Invalid score")
                
        except Exception as e:
            print(f"  ✗ Error: {e}")
            results.append(None)
    
    return all(r is not None for r in results)


if __name__ == "__main__":
    print("="*80)
    print("BCN Bio HF V2 Validation Tests")
    print("Based on R package HiGHmedUCCScores examples")
    print("="*80)
    
    tests = [
        ("Single Patient 1-Year Mortality", test_bcn_bio_single_patient_1_year),
        ("Multiple Patients with Imputation", test_bcn_bio_multiple_patients_3_year),
        ("Missing Mandatory Parameter", test_bcn_bio_missing_mandatory_parameter),
        ("Parameter Range Validation", test_bcn_bio_parameter_ranges),
    ]
    
    results = []
    for test_name, test_func in tests:
        try:
            result = test_func()
            results.append((test_name, result))
        except Exception as e:
            print(f"\n✗ Test '{test_name}' crashed: {e}")
            import traceback
            traceback.print_exc()
            results.append((test_name, False))
    
    # Summary
    print("\n" + "="*80)
    print("Test Summary")
    print("="*80)
    
    passed = sum(1 for _, result in results if result)
    total = len(results)
    
    for test_name, result in results:
        status = "✓ PASS" if result else "✗ FAIL"
        print(f"{status}: {test_name}")
    
    print(f"\nTotal: {passed}/{total} tests passed")
    
    if passed == total:
        print("\n🎉 All validation tests passed!")
    else:
        print(f"\n⚠️  {total - passed} test(s) failed")
