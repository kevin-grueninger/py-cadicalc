# BCN Bio Test Patient Variants

This directory contains several patient parameter variants for testing the BCN Bio-HF calculator implementation.

## Patient Files

### 1. `parameters_bcn_clinical_only.toml`
**Profile:** Clinical parameters only (no biomarkers)
- Age: 68, Male
- NYHA class III, LVEF 30%
- Sodium: 130, eGFR: 45, Hb: 12
- Furosemide: 60mg/day (>40mg)
- On β-blockers, ACEI, and statin
- **No biomarkers:** NT-proBNP=0, hs-cTnT=0, ST2=0

**Expected Results (from BCN Bio calculator):**
- 1-year mortality: ~21%
- 2-year mortality: ~42.2%
- 3-year mortality: ~59.3%

**Use Case:** Testing Model 1 (clinical-only) calculations

---

### 2. `parameters_bcn_reduced_risk.toml`
**Profile:** Same clinical parameters + LOW biomarker values
- Same clinical profile as clinical-only
- **With biomarkers:**
  - NT-proBNP: 900 ng/L (LOW)
  - hs-cTnT: 14 ng/L (LOW)
  - ST2: 40 ng/L (LOW)

**Expected Results (from BCN Bio calculator):**
- 1-year mortality: ~10.7%
- 2-year mortality: ~22.5%
- 3-year mortality: ~34.4%

**Use Case:** Testing Model 8 (all biomarkers) with favorable biomarker profile showing reduced risk

---

### 3. `parameters_bcn_high_risk.toml`
**Profile:** Same clinical parameters + HIGH biomarker values
- Same clinical profile as clinical-only
- **With biomarkers:**
  - NT-proBNP: 2500 ng/L (HIGH)
  - hs-cTnT: 70 ng/L (HIGH)
  - ST2: 140 ng/L (HIGH)

**Expected Results (from BCN Bio calculator):**
- 1-year mortality: ~34.8%
- 2-year mortality: ~61.8%
- 3-year mortality: ~79.7%

**Use Case:** Testing Model 8 (all biomarkers) with adverse biomarker profile showing increased risk

---

### 4. `parameters_bcn_extreme_values.toml`
**Profile:** Edge case testing with extreme values
- Age: 85 (elderly)
- Female
- NYHA class IV, LVEF 15% (very severe)
- Multiple comorbidities
- eGFR: 300 (should be capped at 99th percentile ~110)
- Very high biomarkers: NT-proBNP=10000, hs-cTnT=500, ST2=500
- Hemoglobin: 8 (very low)

**Use Case:** Testing parameter range validation, percentile capping, and handling extreme values

---

### 5. `parameters_bcn_low_risk.toml`
**Profile:** Low-risk young patient
- Age: 50 (young)
- Female
- NYHA class I, LVEF 60% (preserved)
- Minimal comorbidities
- Normal labs: eGFR=90, Sodium=140, Hb=14
- Very low biomarkers: NT-proBNP=100, hs-cTnT=5, ST2=20
- Recent HF diagnosis (4 months)

**Use Case:** Testing lower boundary of mortality predictions

---

## Parameter Mapping: TOML → BCN Bio

| TOML Parameter | BCN Bio Parameter | Notes |
|----------------|-------------------|-------|
| `dob` | `age` | Calculated from DOB |
| `sex = "Male"` | `female = 0` | Male=0, Female=1 |
| `nyha_stage` | `nyha` | 1-4 → Preprocessed to binary (I/II=0, III/IV=1) |
| `lvef` | `lvef` | Percentage → Preprocessed to binary (>=45=1, <45=0) |
| `sodium` | `sodium` | mmol/L |
| `egfr` | `egfr` | ml/min/1.73m² |
| `hemoglobin` | `hemoglobin` | g/dL |
| `furosemide.dose` | `furosemide1/2` | <=40mg=furosemide1, >40mg=furosemide2 |
| `beta_blocker` | `betablocker` | Boolean |
| `ace_inhibitor` | `acei_arb` | Boolean |
| `atorvastatin` (or others) | `statin` | Any statin present |
| `first_diagnosis` | `hf_duration` | Months since diagnosis |
| `diabetes_mellitus` | `diabetes` | Boolean |
| `treatment_in_hospital` | `hospitalization_last_year` | Boolean |
| `mineralocorticoid_receptor_antagonist` | `mra` | Boolean |
| `cardiac_device_implantation` | `icd` | Boolean (may need CRT separate) |
| `sacubitril_valsartan` | `arni` | Boolean |
| `nt_probnp` | `ntprobnp` | ng/L |
| `troponin_t_hs_ctnt` | `hs_ctnt` | ng/L |
| `st2` | `st2` | ng/L |

## Testing Instructions

### Load and Test a Patient Variant

```python
from cadicalc.score.importer import ScoreImporter
from pathlib import Path
import toml

# Load BCN Bio score
scores_dir = Path("resources/data/scores")
importer = ScoreImporter(scores_dir)
bcn_score = importer.get_score("BCN-BIO Score Calculation Rules - Version 2 (2018)")

# Load patient parameters
patient_file = "parameters_bcn_clinical_only.toml"
patient_data = toml.load(patient_file)

# Map TOML parameters to BCN Bio format
from datetime import date

params = {
    "age": (date.today() - patient_data["dob"]).days // 365,
    "female": 0 if patient_data["sex"] == "Male" else 1,
    "nyha": patient_data["heart_insufficiency"]["nyha_stage"],
    "lvef": patient_data["lvef"],
    "sodium": patient_data["sodium"],
    "egfr": patient_data["egfr"],
    "hemoglobin": patient_data["hemoglobin"],
    # ... add remaining parameter mappings
}

# Calculate score
result = bcn_score.evaluate(params)
print(f"Mortality risk: {result['score']:.1f}%")
```

### Run Pytest Validation Tests

```bash
# Run all validation tests
pytest tests/score/test_bcn_bio_validation.py -v

# Run specific test class
pytest tests/score/test_bcn_bio_validation.py::TestBCNBioReferenceValues -v

# Run parametrized tests
pytest tests/score/test_bcn_bio_validation.py::TestBCNBioReferenceValues::test_clinical_only_mortality -v
```

## Expected Validation Results

### Scenario Comparison

| Scenario | NT-proBNP | hs-cTnT | ST2 | 1yr | 2yr | 3yr |
|----------|-----------|---------|-----|-----|-----|-----|
| Clinical Only | 0 | 0 | 0 | 21.0% | 42.2% | 59.3% |
| Reduced Risk | 900 | 14 | 40 | 10.7% | 22.5% | 34.4% |
| High Risk | 2500 | 70 | 140 | 34.8% | 61.8% | 79.7% |

**Observation:** Adding low biomarker values reduces mortality risk by ~50% compared to clinical-only model, demonstrating the prognostic value of biomarkers.

## Notes

- All test patients share the same clinical profile (age 68, male, NYHA III, LVEF 30%, etc.)
- Only biomarker values differ between scenarios
- Expected values are from the official BCN Bio-HF web calculator
- Pytest tests allow ±0.5% tolerance for clinical-only, ±1% for biomarker models
- Extreme values patient tests parameter validation and capping logic
- Low risk patient tests lower boundary of mortality predictions

## References

- Lupón et al. (2018) - DOI: 10.1002/ejhf.949
- Web Calculator: http://ww2.bcnbiohfcalculator.org/web/calculations
- R Package: https://github.com/dieterich-lab/HiGHmedUCCScores
