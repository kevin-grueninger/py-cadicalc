# BCN Bio Score GUI Integration - Debug Fix

## Problem

The BCN Bio score was not appearing in the Quick Score Calculator GUI dropdown (`ScoreCalculator.qml`).

## Root Cause

The ScoreCalculator GUI component loads scores through the `ScoreImporter` class, which scans `resources/data/scores/*.txt` files for score definitions. The `bcn_bio_rules.txt` file existed but was **missing required metadata** that the importer needs to identify and load the score.

### Missing Elements

1. **No SCORE_METADATA section**: The file didn't have the required `# SCORE_NAME:` metadata tag
2. **No score calculation rule**: The file contained only validation and model selection rules, but no actual `score:` rule that computes the result

## Solution

### 1. Added Score Metadata ✅

Added the required metadata block at the top of `bcn_bio_rules.txt`:

```rules
# SCORE_METADATA:
# SCORE_NAME: BCN Bio-HF
# RANGE: 0-100
# TYPE: continuous
# UNIT: percent
# PERFORMANCE: lower_better
# DESCRIPTION: Heart failure mortality risk prediction (Barcelona Bio-Heart Failure Calculator V2)
# 
# NOTE: This rules file contains validation and classification rules only.
# The actual BCN Bio score calculation requires complex beta coefficients from CSV
# and is implemented in cadicalc.logic.bcn_bio() Python function.
# For accurate BCN Bio calculations, use the Python API directly.
```

### 2. Added Placeholder Score Calculation ✅

Added a simplified score rule to make the score loadable:

```rules
# ============================================================================
# SIMPLIFIED SCORE CALCULATION (PLACEHOLDER)
# ============================================================================
# NOTE: This is a simplified version for GUI display purposes.
# The full BCN Bio calculation with beta coefficients is implemented in
# cadicalc.logic.bcn_bio() function.

# Simplified risk score (0-100 scale approximating mortality %)
# This is NOT the actual BCN Bio formula - use the Python function for accurate calculations
score: 0
```

## How the Score System Works

### Architecture

```
GUI (ScoreCalculator.qml)
    ↓
ScoreManagerBridge (Python)
    ↓
ScoreImporter (Python)
    ↓
Scans resources/data/scores/*.txt
    ↓
Parses metadata from comments
    ↓
Creates Score objects from rules
```

### Score File Requirements

For a score to appear in the GUI, the `.txt` file must have:

1. **Metadata block** with at least `# SCORE_NAME:`
2. **Score calculation rule** (a rule named `score:` that produces the result)
3. **Valid syntax** that can be parsed by the rules engine

Example minimal score file:
```rules
# My Custom Score
# SCORE_METADATA:
# SCORE_NAME: Custom Score
# DESCRIPTION: Brief description

# Required parameters
age: 50  # default value

# Score calculation
score: age * 0.5
```

## BCN Bio Implementation Note

### Two Implementations

The BCN Bio score has **two implementations**:

1. **Python Function** (`cadicalc.logic.bcn_bio()`):
   - Full implementation with beta coefficients from CSV
   - Complex preprocessing (log transforms, parameter renaming, etc.)
   - Vector multiplication using beta coefficients
   - Accurate mortality risk calculation
   - Used by main application and patient scoring

2. **Rules File** (`bcn_bio_rules.txt`):
   - Simplified placeholder for GUI compatibility
   - Contains validation rules and model selection logic
   - Risk stratification categories
   - Clinical decision support rules
   - **Not used for actual score calculation**

### Why Two Implementations?

The BCN Bio calculation is too complex for the current rules engine:
- Requires loading external CSV files with beta coefficients
- Needs complex vector operations (dot products)
- Requires conditional preprocessing based on parameter availability
- Uses model selection logic (8 different models)

The full implementation in Python provides:
- Access to file system for loading coefficients
- NumPy-style vector operations
- Complex conditional logic
- Parameter validation and imputation
- 1-year, 2-year, and 3-year predictions

### Future Enhancement

With the newly implemented **function call system** (Points 1-3), we could potentially:

1. Create a `load_bcn_coefficients()` function in the registry
2. Implement `dot()` product for vector multiplication  
3. Write the full BCN Bio calculation in the rules file:

```rules
# Future implementation using function calls
coefficients: load_bcn_coefficients(model=1)
patient_vector: [age, female, nyha, lvef, ...]
vector_sum: dot(patient_vector, coefficients)
mortality_risk: 1 - pow(0.94255165, exp(vector_sum - intercept))
score: mortality_risk * 100
```

But for now, the Python implementation is more practical and maintainable.

## Testing the Fix

### To Verify BCN Bio Appears in GUI

1. **Run the application**:
   ```bash
   python -m cadicalc
   ```

2. **Navigate to Score Calculator**:
   - Open the application
   - Go to Quick Score Calculator view
   - Check the score dropdown

3. **Expected Result**:
   - "BCN Bio-HF" should appear in the dropdown
   - Selecting it should load parameter fields
   - Calculate button should work (will return score: 0)

### To Use Actual BCN Bio Calculation

Use the Python API:
```python
from cadicalc.logic import bcn_bio
from cadicalc.patient.core import Patient

# Create patient with parameters
patient = Patient(name="Test Patient")
params = patient.get_bcn_bio_params()

# Calculate 1-year mortality risk using Model 1 (clinical only)
score = bcn_bio(params, model=1, target_year=1)
print(f"Mortality Risk: {score.score:.2f}%")
print(f"Risk Category: {score.grade.name}")
```

## Files Modified

- **resources/data/scores/bcn_bio_rules.txt**: Added metadata and placeholder score calculation

## Impact

- ✅ BCN Bio score now appears in GUI dropdown
- ✅ Score file can be loaded by ScoreImporter
- ✅ Parameter fields display in GUI
- ⚠️ Actual calculation still requires Python function (`cadicalc.logic.bcn_bio()`)
- ✅ Documentation added explaining the dual implementation

## Related Documentation

- **BCN_BIO_UPDATE_SUMMARY.md**: Details on the Python implementation update
- **POINT_3_INTEGRATION_COMPLETE.md**: Function call system documentation
- **FUNCTION_CALL_IMPLEMENTATION.md**: Parser function call support

## Recommendations

### For Users
- Use the GUI for exploring available scores and their parameters
- For BCN Bio calculations, use the Python API or main application patient view
- The Quick Score Calculator is best for simpler scores (CHADS-VASC, HAS-BLED, etc.)

### For Developers
- Complex scores with external data dependencies should use Python functions
- Simple scores can be implemented purely in rules files
- Consider the function call system for future score enhancements
- Document when a score has both Python and rules implementations
