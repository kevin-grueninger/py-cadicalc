# BCN Bio HF V2 Validation Tests

## Overview
Created comprehensive validation tests based on the R package `HiGHmedUCCScores` examples to ensure our Python implementation matches the reference implementation.

## Test File
**Location:** `test_bcn_bio_validation.py`

## Test Cases

### 1. Single Patient - 1 Year Mortality
**Purpose:** Validates basic score calculation for a single patient with all parameters provided.

**R Example Parameters:**
```r
calc_bcn_biohf_v2(
    target_param = "1_year_mort",
    selected_model = "model1",
    age = 68,
    gender_f = 0,
    nyha = "III",
    lv_ef = 30,
    sodium = 130,
    egfr = 45,
    hb = 12,
    furosemide2 = 1,
    statin = 1,
    acei_arb = 1,
    betablock = 1,
    hf_duration = 10,
    diabetes = 0,
    prev_admission = 1,
    mra = 0,
    icd = 1,
    crt = 0,
    arni = 0
)
```

**Python Mapping:**
- `gender_f` → `female`
- `lv_ef` → `lvef`
- `hb` → `hemoglobin`
- `betablock` → `betablocker`
- `prev_admission` → `hospitalization_last_year`
- `nyha="III"` → `nyha=3`

**Expected Result:** Valid mortality risk score between 0-100%

---

### 2. Multiple Patients with Value Imputation
**Purpose:** Tests the parameter validation and imputation logic that handles:
- Missing values (imputed with median)
- Out-of-range values (clamped to percentiles)

**Test Patients:**
1. **Patient 1** (egfr=45): Normal baseline
2. **Patient 2** (egfr=NA): Missing value → should be imputed with median (51.2)
3. **Patient 3** (egfr=51.2): Explicit median value
4. **Patient 4** (egfr=300): Too high → should be capped at 99th percentile (110)
5. **Patient 5** (egfr=110): Explicit 99th percentile value

**Expected Results:**
- Patient 2 score ≈ Patient 3 score (both use median)
- Patient 4 score ≈ Patient 5 score (both use 99th percentile)

**R Implementation Logic:**
```r
check_values <- function(patient_parameter, parameter_name) {
    dplyr::case_when(
        is.na(patient_parameter) ~ median_impute,
        patient_parameter < lower_limit ~ lower_limit,
        patient_parameter > upper_limit ~ upper_limit,
        TRUE ~ patient_parameter
    )
}
```

---

### 3. Missing Mandatory Parameter
**Purpose:** Validates that the system correctly detects and reports missing mandatory parameters.

**Test:** Calculate score without `age` parameter

**Expected Result:** 
- Raise `ValueError` with message mentioning missing `age` parameter
- R implementation shows warning: `Parameter "age" was not provided, but is required in the model!`

---

### 4. Parameter Range Validation
**Purpose:** Tests extreme values for multiple parameters to ensure proper handling.

**Test Cases:**
- **Sodium:**
  - Normal: 130 mmol/L
  - Very low: 100 mmol/L (should be clamped to 1st percentile)
  - Very high: 160 mmol/L (should be clamped to 99th percentile)
  
- **Hemoglobin:**
  - Normal: 12 g/dL
  - Very low: 5 g/dL (should be clamped)
  - Very high: 20 g/dL (should be clamped)

**Expected Result:** All calculations succeed with valid scores (0-100%)

---

## Parameter Mapping Reference

### R → Python Parameter Names

| R Parameter | Python Parameter | Notes |
|------------|------------------|-------|
| `age` | `age` | Same |
| `gender_f` | `female` | Renamed for clarity |
| `nyha` | `nyha` | String in R ("I","II","III","IV"), Integer in Python (1,2,3,4) |
| `lv_ef` | `lvef` | Renamed (Left Ventricular Ejection Fraction) |
| `sodium` | `sodium` | Same |
| `egfr` | `egfr` | Same |
| `hb` | `hemoglobin` | Expanded abbreviation |
| `furosemide1` | `furosemide1` | Same |
| `furosemide2` | `furosemide2` | Same |
| `statin` | `statin` | Same |
| `acei_arb` | `acei_arb` | Same |
| `betablock` | `betablocker` | Expanded |
| `ntprobnp` | `ntprobnp` | Same |
| `hstnt` | `hs_ctnt` | High-sensitivity cardiac troponin |
| `st2` | `st2` | Same |
| `hf_duration` | `hf_duration` | Same |
| `diabetes` | `diabetes` | Same |
| `prev_admission` | `hospitalization_last_year` | Renamed for clarity |
| `mra` | `mra` | Mineralocorticoid receptor antagonist |
| `icd` | `icd` | Implantable cardioverter-defibrillator |
| `crt` | `crt` | Cardiac resynchronization therapy |
| `arni` | `arni` | Angiotensin receptor-neprilysin inhibitor |

---

## Expected Validation Ranges (from R package)

Based on the training population (1st and 99th percentiles):

| Parameter | Min (1st %ile) | Max (99th %ile) | Median | Unit |
|-----------|----------------|-----------------|--------|------|
| `lv_ef` | TBD | TBD | TBD | % |
| `sodium` | TBD | TBD | TBD | mmol/L |
| `egfr` | TBD | 110 | 51.2 | ml/min/1.73m² |
| `hb` | TBD | TBD | TBD | g/dL |
| `hf_duration` | TBD | TBD | TBD | months |

*Note: TBD values need to be extracted from the R package's `bcn_hf_score_settings` data*

---

## Running the Tests

```bash
# Configure Python environment
python -m cadicalc.configure_python_environment

# Run validation tests
python test_bcn_bio_validation.py
```

**Expected Output:**
```
================================================================================
BCN Bio HF V2 Validation Tests
Based on R package HiGHmedUCCScores examples
================================================================================

================================================================================
Test 1: Single Patient - 1 Year Mortality
================================================================================
...
✓ Calculation successful!
  Score: XX.XX% mortality risk

================================================================================
Test 2: Multiple Patients with Imputation - 3 Year Mortality
================================================================================
...
✓ Patient 2 (NA) ≈ Patient 3 (median 51.2)
✓ Patient 4 (300 capped) ≈ Patient 5 (99th percentile 110)

================================================================================
Test Summary
================================================================================
✓ PASS: Single Patient 1-Year Mortality
✓ PASS: Multiple Patients with Imputation
✓ PASS: Missing Mandatory Parameter
✓ PASS: Parameter Range Validation

Total: 4/4 tests passed

🎉 All validation tests passed!
```

---

## Next Steps

1. **Extract R Reference Values:**
   - Load `bcn_hf_score_settings` from R package
   - Extract min/max/median for all parameters
   - Add to BCN Bio rules file default values

2. **Run R Code for Comparison:**
   - Install R and `HiGHmedUCCScores` package
   - Run exact same test cases
   - Compare numerical outputs (should match to 6+ decimal places)

3. **Add to CI/CD:**
   - Include validation tests in test suite
   - Set up automated comparison with R package outputs
   - Flag any deviations > 0.1% as failures

4. **Document Differences:**
   - Any intentional differences from R implementation
   - Justification for parameter name changes
   - Edge case handling differences

---

## References

- **R Package:** [HiGHmedUCCScores](https://github.com/dieterich-lab/HiGHmedUCCScores)
- **Paper (V2):** Lupón et al. (2018) - DOI: 10.1002/ejhf.949
- **Web Calculator:** http://ww2.bcnbiohfcalculator.org/web/calculations
